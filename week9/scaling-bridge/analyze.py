"""Audit valid matched requests and export question-paired changes."""
import csv
import json
import sys
from pathlib import Path

from summarize import CONTRASTS


def load(root):
    phases = {}
    for path in sorted((root/"scored").glob("*.json")):
        phase = json.loads(path.read_text())
        arm = phase["summary"]
        validity = json.loads((root/"validity"/path.name).read_text())
        if not validity["valid"]:
            continue
        records = [r for r in phase["rows"] if r["scored"]]
        by_request = {(r["question_id"],r["seed"]):r for r in records}
        if len(by_request) != arm["planned"]:
            raise ValueError(f"Missing or duplicate scored requests in {path.name}")
        for field, key in (("correct_on_time","good"), ("correct","correct"),
                           ("total_output_tokens","output_tokens")):
            if arm[field] != sum(r[key] for r in records):
                raise ValueError(f"Request sums disagree for {field} in {path.name}")
        phases[arm["block"],arm["arm"]] = (arm,by_request)
    return phases


def compare(phases):
    for block in sorted({b for b,_ in phases}):
        for treatment,control in CONTRASTS:
            if (block,treatment) not in phases or (block,control) not in phases:
                continue
            a,rows_a = phases[block,treatment]
            b,rows_b = phases[block,control]
            if a["trace_sha256"] != b["trace_sha256"] or rows_a.keys() != rows_b.keys():
                raise ValueError(f"Unmatched paired requests for {block} {treatment} {control}")
            output = dict(block=block,coin_seed=a["coin_seed"],slots=a["slots"],
                          treatment=treatment,control=control,paired_requests=len(rows_a))
            for key, metric in (("good","on_time_correct"),("correct","eventual_correct")):
                output[metric+"_gained"] = sum(rows_a[q][key] and not rows_b[q][key] for q in rows_a)
                output[metric+"_lost"] = sum(rows_b[q][key] and not rows_a[q][key] for q in rows_a)
            output["output_tokens_delta"] = a["total_output_tokens"] - b["total_output_tokens"]
            yield output


if __name__ == "__main__":
    root = Path(sys.argv[1])
    results = list(compare(load(root)))
    if results:
        with (root/"request-paired.csv").open("w",newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
