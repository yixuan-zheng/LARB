"""Qualify, freeze, and score one GPU's bridge using the Week 9 replay."""
import asyncio
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time

import aiohttp
import pilot
from audit import check_requests
from bridge_policy import OPTIONAL
from replay import ready
from summarize import contrasts, write_tables

SLOTS = int(os.environ.get("SLOTS", "16"))
ROOT = pilot.root
EXPORT = pilot.out
pilot.out = ROOT / "evidence"
PROTOCOL = json.loads((ROOT/"protocol.json").read_text())
THRESHOLD = PROTOCOL["threshold_by_slots"][str(SLOTS)]
DEADLINE = PROTOCOL["deadline_seconds"]


def schedule(questions, calibration, pulse):
    """Prefill active slots, build backlog with a pulse, then submit signals under pressure."""
    prefill_signal = 24 if SLOTS == 32 else 12
    pulse_filler = 20 if SLOTS == 32 else 16
    order = [
        (questions[:prefill_signal], "signal", 0, PROTOCOL["prefill_interval_seconds"]),
        ([calibration[i % len(calibration)] for i in range(SLOTS-prefill_signal)], "filler",
         prefill_signal * PROTOCOL["prefill_interval_seconds"], PROTOCOL["prefill_interval_seconds"]),
        ([calibration[(i+3) % len(calibration)] for i in range(pulse_filler)], "filler",
         pulse, PROTOCOL["pulse_interval_seconds"]),
        (questions[prefill_signal:], "signal",
         pulse+pulse_filler*PROTOCOL["pulse_interval_seconds"]+PROTOCOL["minimum_follow_on_gap_seconds"],
         PROTOCOL["follow_on_interval_seconds"]),
    ]
    return [(q, label, round(start+j*spacing, 4)) for batch,label,start,spacing in order
            for j,q in enumerate(batch)]


def make_trace(name, plan, seed, *, scored):
    rows = []
    for i, (question, label, at) in enumerate(plan):
        row = dict(question_id=question["question_id"], reference=question["answer"],
                   arrival_s=at, deadline_s=DEADLINE, trace_id=f"{name}-{i}",
                   seed=question["generation_seed"] if scored and label=="signal" else seed+i,
                   scored=scored and label=="signal", initial_budget=None,
                   **{"class":label})
        rows.append(row)
    path = pilot.out/"traces"/f"{name}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row)+"\n" for row in rows))
    return rows,path


def publish(relative):
    source = pilot.out/relative
    target = EXPORT/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_file():
        temp = target.with_name(target.name+".partial")
        shutil.copy2(source,temp)
        temp.replace(target)


async def measure(session, name, arm, plan, seed, *, scored, block=None):
    trace,path = make_trace(name,plan,seed,scored=scored)
    phase = f"{name}-{arm}"
    try:
        summary, rows = await pilot.phase(session,name,arm,trace,path,DEADLINE)
    finally:
        for directory in ("validity","cut-audit"):
            publish(f"{directory}/{phase}.json")
    metadata = [dict(t, coin=q.get("coin"), selected=q.get("selected"),
                     shuffle_mode=q.get("shuffle_mode")) for t,(q,_,_) in zip(trace,plan,strict=True)]
    records = [json.loads((pilot.out/"requests"/f'{row["key"]}.json').read_text()) for row in rows]
    from cuts import reconcile
    cuts = reconcile({r["key"]:r for r in records}, [r["key"] for r in records], pilot.out/"worker.jsonl")
    cuts["cuts"] = sum(len(r["cut_events"]) for r in records)
    counts = check_requests(records, metadata, arm, THRESHOLD, cuts)
    counts["correct_any"] = sum(row["correct"] for row in rows)
    counts["normal_any"] = sum(row["normal"] for row in rows)
    # Qualification traces deliberately contain no scored rows. Use worker audit for cut counts.
    counts["peak_running"] = peak_for(name,arm)
    for row, record in zip(rows,records,strict=True):
        row.update(mode=record["mode"], pressure=record["pressure_at_arrival"],
                   worker_cuts=record["cut_events"])
    if scored:
        signal_rows = [row for row in rows if row["scored"]]
        summary.update(**counts, mean_output_tokens=summary["total_output_tokens"]/len(signal_rows), block=block["id"], coin_seed=block["coin_seed"], slots=SLOTS,
                       threshold=THRESHOLD, traffic_requests=len(trace),
                       trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                       p95_latency_s=pilot.analysis._q([r["latency_seconds"] for r in signal_rows],.95))
        pilot.config.write_json(EXPORT/"scored"/f"{phase}.json",dict(summary=summary, rows=rows))
    else:
        pilot.config.write_json(EXPORT/"qualification"/f"{phase}.json",counts)
    publish(f"traces/{path.name}")
    return counts, summary


def peak_for(condition, arm):
    prefix = f"{condition}--{arm}--"
    peak = 0
    with (pilot.out/"scheduler.jsonl").open() as stream:
        for line in stream:
            step = json.loads(line)
            peak = max(peak, sum(item["key"].startswith(prefix) for item in step.get("active", [])))
    return peak


async def experiment(server, manifest, started):
    calibration = manifest["calibration"]
    repeated = [calibration[i % len(calibration)] for i in range(36)]
    connector = aiohttp.TCPConnector(keepalive_timeout=180, limit=128)
    async with aiohttp.ClientSession(connector=connector,
                                     timeout=aiohttp.ClientTimeout(total=2100),
                                     trace_configs=[pilot.transport_trace()]) as session:
        await asyncio.wait_for(ready(server,session),720)
        publish("server-config.json")
        async def preconnect():
            async with session.get(pilot.url+"/health") as response:
                response.raise_for_status()
                await response.read()
        await asyncio.gather(*(preconnect() for _ in range(SLOTS)))
        warmup = [(q,"filler",at) for q,at in zip(calibration,PROTOCOL["quiet_schedule_seconds"])]
        rows,path = make_trace("warm",warmup,979000,scored=False)
        await pilot.phase(session,"warm","fixed4k",rows,path,DEADLINE,warmup=True)
        fixture = [(q,"signal",at) for q,at in zip(calibration,PROTOCOL["quiet_schedule_seconds"])]
        short,_ = await measure(session,"quiet-force","qual-short",fixture,980000,scored=False)
        quiet,_ = await measure(session,"quiet-natural","arrival",fixture,981000,scored=False)
        if (not short["binding"] or not short["normal_any"] or not quiet["natural"]
                or not quiet["correct_any"] or quiet["reductions"] or quiet["cuts"]):
            raise RuntimeError(f"Reasoning/quiet gate failed: {short}, {quiet}")
        retry = os.environ.get("BRIDGE_RETRY_BLOCK")
        pulse_candidates = [30] if retry else PROTOCOL["candidate_pulse_start_seconds"]
        for index,pulse in enumerate(pulse_candidates):
            plan = schedule(repeated,calibration,pulse)
            live,_ = await measure(session,f"qual-live-{index}","qual-live",plan,982000,scored=False)
            if (live["peak_running"] == SLOTS and live["max_waiting"] >= THRESHOLD
                    and live["reductions"] and live["binding_cuts"]):
                arrival,_ = await measure(session,f"qual-arrival-{index}","arrival",plan,982000,scored=False)
                if arrival["reductions"] and arrival["peak_running"] == SLOTS and not arrival["cuts"]:
                    break
        else:
            raise RuntimeError("No prespecified traffic shape passed contention and intervention gates")
        blocks = manifest["blocks"]
        plans = {b["id"]:schedule(b["questions"],calibration,pulse) for b in blocks}
        pilot.config.write_json(EXPORT/"traffic-lock.json",dict(
            slots=SLOTS, threshold=THRESHOLD, pulse_start_s=pulse, protocol=PROTOCOL,
            blocks=[dict(block=b["id"], coin_seed=b["coin_seed"],
                         rows=[dict(question=q["question_id"], request_class=label, arrival_s=at,
                                    coin=q.get("coin"),generation_seed=q.get("generation_seed"))
                               for q,label,at in plans[b["id"]]]) for b in blocks]))
        summaries = []
        if retry:
            work = [(i, block) for i,block in enumerate(blocks) if retry in ("all",block["id"])]
            if not work:
                raise ValueError(f"Unknown retry block: {retry}")
            for i,block in work:
                order = ("arrival","coin-arrival","fixed4k","fixed8k","coin","coin-live")
                for arm in order:
                    if time.monotonic()-started > PROTOCOL["max_core_start_elapsed_seconds"]:
                        raise RuntimeError("Core time guard; completed phases remain available")
                    await score(block,arm,i,plans,session,summaries)
            return "scored"
        # Interleave complete matched comparisons across blocks. No optional arm runs first.
        for index in range(6):
            for i, block in enumerate(blocks):
                if time.monotonic()-started > PROTOCOL["max_core_start_elapsed_seconds"]:
                    raise RuntimeError("Core time guard; completed phases remain available")
                await score(block,PROTOCOL["core_block_order"][i][index],i,plans,session,summaries)
        if time.monotonic()-started <= PROTOCOL["max_optional_start_elapsed_seconds"]:
            for i,block in enumerate(blocks):
                for arm in OPTIONAL[::1 if i==0 else -1]:
                    await score(block,arm,i,plans,session,summaries)
        return "scored"


async def score(block, arm, index, plans, session, summaries):
    name = block["id"]
    _,summary = await measure(session,name,arm,plans[name],990000+index*1000,scored=True,block=block)
    summaries.append(summary)
    pilot.config.write_json(EXPORT/"summaries.json",summaries)
    paired = contrasts(summaries)
    pilot.config.write_json(EXPORT/"paired.json",paired)
    write_tables(EXPORT,summaries,paired)


def stop(_signum, _frame):
    raise KeyboardInterrupt


def main():
    signal.signal(signal.SIGTERM,stop)
    manifest = json.loads((ROOT/"bridge-workload.json").read_text())
    pilot.questions = [q for b in manifest["blocks"] for q in b["questions"]]
    pilot.calibration = manifest["calibration"]
    pilot.write_inputs()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        pilot.port = sock.getsockname()[1]
    pilot.url = f"http://127.0.0.1:{pilot.port}"
    EXPORT.mkdir(parents=True,exist_ok=True)
    pilot.out.mkdir(parents=True,exist_ok=True)
    env = pilot.runner.server_env({"LARB_ENFORCE_EAGER":"1","LARB_CONTRACT":"legacy"},pilot.out,pilot.port)
    try:
        with (pilot.out/"server.log").open("w") as log:
            server = subprocess.Popen([sys.executable,"-u",str(ROOT/"server_start.py")],
                                      stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
            try:
                result = asyncio.run(experiment(server,manifest,time.monotonic()))
            finally:
                if server.poll() is None:
                    os.killpg(server.pid,signal.SIGTERM)
                    try:
                        server.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        os.killpg(server.pid,signal.SIGKILL)
        pilot.config.write_json(EXPORT/"status.json",dict(completed=result=="scored", outcome=result))
    except BaseException as exc:
        pilot.config.write_json(EXPORT/"status.json",dict(completed=False,error=repr(exc)))
        raise
    finally:
        for name in ("server.log","server-config.json","worker.jsonl"):
            publish(name)


if __name__ == "__main__":
    main()
