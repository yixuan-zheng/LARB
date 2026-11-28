"""Stage Week 9 reference plus the bridge-specific policy and harness."""
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
reference = here.parent / "adaptive-reasoning/integration"
target = Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(reference / "stage_reference.py"), str(target)], check=True)
for name in ("bridge.py", "audit.py", "summarize.py", "freeze.py", "protocol.json", "test_bridge.py", "test_http_bridge.py"):
    shutil.copy2(here / name, target)
shutil.copy2(here / "policy.py", target / "bridge_policy.py")
path = target / "routed_contract.py"
code = path.read_text()
path.write_text("from bridge_policy import ARMS, choose\n\n" + code[code.index("def prefixes("):])
server = target / "repo/week7/scaled-serving/code/larb_scaled/server.py"
code = server.read_text()
old = (
    "    mode, budget, live = choose(ARM, question, len(waiting) >= threshold)\n"
    '    if request_class == "filler":\n'
    "        mode, budget, live = 2, 256, False"
)
new = (
    "    mode, budget, live = choose(ARM, question, len(waiting) >= threshold,\n"
    "                                request_class=request_class)"
)
assert code.count(old) == 1
server.write_text(code.replace(old, new))
