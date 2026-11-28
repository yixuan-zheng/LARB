"""Independent admission and in-flight switches for the Week 9 server."""
CORE = ("arrival", "coin-arrival", "fixed4k", "fixed8k", "coin", "coin-live")
OPTIONAL = ("combined", "shuffle-load")
LIVE = {"coin-live", *OPTIONAL, "qual-live"}
ADMISSION = {"arrival", "coin-arrival", *LIVE}
ARMS = (*CORE, *OPTIONAL, "qual-short", "qual-live")


def choose(arm, question, pressure, *, request_class="signal"):
    if arm not in ARMS:
        raise ValueError(arm)
    if request_class == "filler":
        return 2, 1024, False
    if arm.startswith("coin"):
        mode = question["coin"]
    elif arm == "combined":
        mode = question["selected"]
    elif arm == "shuffle-load":
        mode = question["shuffle_mode"]
    else:
        mode = 2
    budget = (0, 2048, 8192)[mode]
    if arm == "qual-short":
        return mode, 32, False
    if arm == "fixed4k" or (mode == 2 and pressure and arm in ADMISSION):
        budget = 4096
    return mode, budget, arm in LIVE
