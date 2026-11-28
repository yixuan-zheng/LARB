"""Check the closeout against compact archived records and Markdown links."""
import csv
import json
import re
from pathlib import Path

from analyze import load, compare

ROOT = Path(__file__).resolve().parent
RUNS = {
    "L40S · 16": ("16-7389307",12),
    "H100 · 32": ("32-7386237",9),
    "A100 · 32": ("32-7386301",9),
}
report = (ROOT/"FINAL-REPORT.md").read_text()
for label,(name,expected) in RUNS.items():
    directory = ROOT/"results"/name
    phases = load(directory)
    assert len(phases)==expected
    for block,arm in phases:
        path = directory/"validity"/f"{block}-{arm}.json"
        validity = json.loads(path.read_text())
        assert validity["client_max_s"]<=.1 and validity["engine_submission_max_s"]<=.25
        assert validity["client_errors"]==0
        assert validity["planned"]==validity["recorded_receipts"]==(56 if expected==12 else 64)
    if expected==9:
        rejected = json.loads((directory/"validity/block-2-coin-live.json").read_text())
        assert not rejected["valid"] and rejected["engine_submission_max_s"]>.25
        assert all((block,"coin-live") not in phases for block in ("block-1","block-2"))
    summaries = [[phases[f"block-{i}",arm][0] for i in (1,2)] for arm in ("arrival","coin-arrival")]
    correct,good,tokens = ([sum(s[key] for s in a) for a in summaries]
                           for key in ("correct","correct_on_time","total_output_tokens"))
    gain = 100*(good[1]/good[0]-1)
    loss = 100*(correct[1]-correct[0])/72
    savings = 100*(1-tokens[1]/tokens[0])
    line = (f"| {label} | {good[0]} → {good[1]} | +{gain:.1f}% | {correct[0]} → {correct[1]} | "
            f"−{abs(loss):.2f} pp | {tokens[0]:,} → {tokens[1]:,} (−{savings:.1f}%) |")
    assert line in report, line
    assert len(list(compare(phases)))>0
    print(f"{label}: {expected} accepted phases, primary report row verified")

for block in (1,2):
    def trace(run):
        return (ROOT/"results"/run/"traces"/f"block-{block}.jsonl").read_bytes()
    assert trace("32-7386237")==trace("32-7386301")
with (ROOT/"results/accuracy-audit/accuracy-by-arm.csv").open(newline="") as stream:
    audit = list(csv.DictReader(stream))
assert len(audit)==31
assert sum(int(r["n"]) for r in audit)==1116
for row in audit:
    root = ROOT/"results"/row["run"].removeprefix("results-")
    scored = json.loads((root/"scored"/f'{row["block"]}-{row["arm"]}.json').read_text())
    assert int(row["frozen_correct"])==scored["summary"]["correct"]
    assert int(row["numeric_correct"])==int(row["frozen_correct"])+int(row["formatting_only"])

links = 0
for doc in [ROOT.parent/"README.md",*ROOT.rglob("*.md")]:
    for link in re.findall(r"\]\(([^ )]+)\)", doc.read_text()):
        if "://" in link or link.startswith(("mailto:", "#")):
            continue
        links += 1
        target, _, anchor = link.partition("#")
        path = doc.parent/target
        assert path.exists(), (doc,link)
        if anchor and path.suffix==".md":
            headings = re.findall(r"^#+ (.+)$",path.read_text(),re.MULTILINE)
            slugs = [re.sub(r"[^\w -]","",head.lower()).replace(" ","-") for head in headings]
            assert anchor in slugs,(doc,link)
print(f"Accuracy audit and identical 32-slot traces verified; {links} relative links resolve.")
