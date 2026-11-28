"""Validate the reasoning and intervention accounting recorded by the server."""
from bridge_policy import LIVE, choose


def check_requests(raw, traces, arm, threshold, cut_summary):
    counts = dict(medium=0, high=0, low=0, answer_tagged=0, natural=0, binding=0,
                  reductions=0, cuts=cut_summary["cuts"],
                  binding_cuts=cut_summary["binding_cuts"], max_waiting=0)
    for trace, record in zip(traces, raw, strict=True):
        if not record["complete"] or record["error"] or record["preemptions"]:
            raise RuntimeError(f"Incomplete or preempted request: {record['key']}")
        if record["answer_cap"] != 2048:
            raise RuntimeError(f"Wrong answer allowance: {record['key']}")
        if trace["class"] == "filler":
            mode, cap, live = 2, 1024, False
        else:
            mode, cap, live = choose(arm, trace, record["waiting_at_arrival"] >= threshold)
            counts[("low", "medium", "high")[mode]] += 1
            counts["reductions"] += int(mode == 2 and cap == 4096 and arm != "fixed4k")
        if (record["mode"], record["initial_budget"]) != (mode, cap):
            raise RuntimeError(f"Wrong mode or admission cap: {record['key']}")
        cue = record["cue_start"]
        if cue is not None:
            counts["binding"] += 1
            cue_tokens = record["cue_ids"]
            emitted = record["token_ids"][cue:cue+len(cue_tokens)]
            if emitted != cue_tokens:
                raise RuntimeError(f"Malformed forced closure: {record['key']}")
        elif mode and record["close_id"] in record["token_ids"]:
            counts["natural"] += 1
        counts["answer_tagged"] += int(record["contract"] == "legacy")
        counts["max_waiting"] = max(counts["max_waiting"], record["waiting_at_arrival"])
        if not live and (record["cut_events"] or record["final_budget"] != cap):
            raise RuntimeError(f"Unexpected cut or cap change: {record['key']}")
    if arm not in LIVE and counts["cuts"]:
        raise RuntimeError(f"Worker logged a cut in {arm}")
    return counts
