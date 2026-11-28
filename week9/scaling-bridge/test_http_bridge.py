"""Run the staged FastAPI handler and replay client with a deterministic CPU engine."""
import asyncio
import json
import os
import socket
import sys
import tempfile
import time
from pathlib import Path
from types import ModuleType, SimpleNamespace

import aiohttp
import uvicorn

import pilot
from bridge_policy import CORE, choose


class FakeEngine:
    def __init__(self, out):
        self.out = out
        self.calls = {}

    async def generate(self, prompt, params, request_id, lora_request):
        assert lora_request == "fixture-adapter"
        state = params.extra_args["larb"]
        self.calls[request_id] = (prompt, state)
        pilot.config.write_json(self.out/"request-state"/f"{request_id}.json",
                                dict(budget=state["budget"], scheduler_start=time.monotonic()))
        yield SimpleNamespace(finished=True, outputs=[
            SimpleNamespace(token_ids=[11,12,13],text=r"\boxed{7}")])


async def check():
    # Stub model and tokenizer imports. Keep the real FastAPI handler,
    # controller arguments, streaming records, HTTP client, and grading.
    request = ModuleType("vllm.lora.request")
    request.LoRARequest = object
    sys.modules[request.__name__] = request
    tokenizer = ModuleType("transformers")
    tokenizer.AutoTokenizer = object
    sys.modules[tokenizer.__name__] = tokenizer
    from larb_scaled import server

    with tempfile.TemporaryDirectory() as scratch, socket.socket() as listener:
        out = Path(scratch)
        engine = FakeEngine(out)
        pilot.out = server.OUT = out
        server.APP.state.engine = engine
        server.ADAPTER = "fixture-adapter"
        server.SAMPLING_PARAMS = SimpleNamespace
        server.CONTRACT = SimpleNamespace(name="legacy",answer_cap=2048,cue=[12],
            close_id=12,eos_id=13,closing_brace_id=None,force_closing_brace=False)
        questions = {
            "high":dict(coin=2), "medium":dict(coin=1), "filler":{},
        }
        server.QUESTIONS = {k:dict(row,prompt="fixture",answer="7",pool="test",
                                  exposure="test",answer_type="integer")
                            for k,row in questions.items()}
        server.RENDERED_PROMPTS = {k:[[90],[91],[92]] for k in questions}
        os.environ["LARB_THRESHOLD"] = "4"
        calls = 0

        def snapshot():
            nonlocal calls
            calls += 1
            return {"waiting":[f"{server.CONDITION}--waiting"]*4 if calls > 1 else []}

        server._queue_snapshot = snapshot
        listener.bind(("127.0.0.1",0))
        listener.listen()
        pilot.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        service = uvicorn.Server(uvicorn.Config(server.APP,log_level="error",lifespan="off"))
        task = asyncio.create_task(service.serve(sockets=[listener]))
        try:
            async with aiohttp.ClientSession(trace_configs=[pilot.transport_trace()]) as session:
                for _ in range(100):
                    if service.started:
                        break
                    await asyncio.sleep(.02)
                assert service.started
                for index, arm in enumerate(CORE):
                    calls = 0
                    order = ("high","high","medium","filler")
                    rows,path = pilot.trace(f"fixture-{index}",[
                        dict(question_id=key,answer="7") for key in order],
                        [0,.30,.60,.90],240,88000)
                    rows[-1].update(scored=False,**{"class":"filler"})
                    path.write_text("".join(json.dumps(row)+"\n" for row in rows))
                    # Client and mock server share a login-host event loop here.
                    # Exercise routing and scoring; the GPU job owns its real timing gate.
                    name = f"fixture-{index}"
                    desc = pilot.runner.make_phase(f"{name}-{arm}",name,arm,path,deadline_s=240)
                    state = await pilot.client.run_phase(session,pilot.url,desc,rows,out)
                    assert state["errors"] == 0 and state["request_count"] == 4
                    records = pilot.analysis.build_rows(rows,state,pilot.analysis.load_requests(out))
                    summary = pilot.analysis.summarize_phase(records,state)
                    assert summary["planned"] == summary["correct_on_time"] == 3
                    assert len(records) == 4 and summary["cuts"] == 0
                    for i, (key, record) in enumerate(zip(order,records,strict=True)):
                        klass = "filler" if key == "filler" else "signal"
                        expected = choose(arm,questions[key],i>0,request_class=klass)
                        prompt, passed = engine.calls[record["key"]]
                        assert prompt["prompt_token_ids"] == [90 + expected[0]]
                        assert passed["budget"] == expected[1]
                        assert passed["policy"] == ("live" if expected[2] else "fixed")
                        assert passed["answer_cap"] == 2048
        finally:
            service.should_exit = True
            await task


if __name__ == "__main__":
    asyncio.run(check())
    print("Real staged HTTP route passed all six arms with mixed signal/filler requests.")
