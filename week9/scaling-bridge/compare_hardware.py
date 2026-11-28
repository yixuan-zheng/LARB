"""Compare frozen requests across hardware cells without pooling timing results."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

from analyze import load


def outcome(row):
    if row["correct"]:
        return "correct"
    if not row["normal"]:
        return row["reason"]
    return row["issue"] or "wrong_answer"


def paired_rows(left, right, questions):
    for block, arm in sorted(left.keys() & right.keys()):
        a, left_rows = left[block, arm]
        b, right_rows = right[block, arm]
        if left_rows.keys() != right_rows.keys() or a["coin_seed"] != b["coin_seed"]:
            raise ValueError(f"Unmatched question IDs or seeds: {block} {arm}")
        for (question_id, seed), x in left_rows.items():
            y = right_rows[question_id, seed]
            mode = questions[question_id]["coin"] if arm.startswith("coin") else 2
            if x["mode"] != mode or y["mode"] != mode:
                raise ValueError(f"Unexpected mode assignment: {question_id} {arm}")
            row = dict(block=block, arm=arm, question_id=question_id,
                       source=questions[question_id]["source"], generation_seed=seed, mode=mode,
                       l40s_slots=a["slots"], h100_slots=b["slots"])
            for label, item in (("l40s",x), ("h100",y)):
                row[f"{label}_outcome"] = outcome(item)
                for field in ("correct","good","initial_budget","final_budget","extracted",
                              "output_tokens","thinking_tokens","answer_tokens","waiting_at_arrival"):
                    row[f"{label}_{field}"] = item[field]
            yield row


def summarize(rows):
    return dict(
        n=len(rows),
        l40s_correct=sum(r["l40s_correct"] for r in rows),
        h100_correct=sum(r["h100_correct"] for r in rows),
        h100_gained=sum(r["h100_correct"] and not r["l40s_correct"] for r in rows),
        h100_lost=sum(r["l40s_correct"] and not r["h100_correct"] for r in rows),
        mean_l40s_output=mean(r["l40s_output_tokens"] for r in rows),
        mean_h100_output=mean(r["h100_output_tokens"] for r in rows),
        changed_initial_cap=sum(r["l40s_initial_budget"] != r["h100_initial_budget"] for r in rows),
        l40s_outcomes=Counter(r["l40s_outcome"] for r in rows),
        h100_outcomes=Counter(r["h100_outcome"] for r in rows),
    )


if __name__ == "__main__":
    l40s, h100, workload, output = map(Path,sys.argv[1:])
    manifest = json.loads(workload.read_text())
    questions = {q["question_id"]:q for b in manifest["blocks"] for q in b["questions"]}
    rows = list(paired_rows(load(l40s),load(h100),questions))
    output.mkdir(parents=True,exist_ok=True)
    with (output/"cross-hardware-requests.csv").open("w",newline="") as stream:
        writer = csv.DictWriter(stream,lineterminator="\n",fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    table = {}
    for arm in sorted({r["arm"] for r in rows}):
        group = [r for r in rows if r["arm"] == arm]
        strata = {
            "overall":group,
            "same_initial_cap":[r for r in group if r["h100_initial_budget"] == r["l40s_initial_budget"]],
            "different_initial_cap":[r for r in group if r["h100_initial_budget"] != r["l40s_initial_budget"]],
        }
        strata.update({f"block:{block}":[r for r in group if r["block"] == block]
                       for block in sorted({r["block"] for r in group})})
        strata.update({f"source:{source}":[r for r in group if r["source"] == source]
                       for source in sorted({r["source"] for r in group})})
        strata.update({f"mode:{mode}":[r for r in group if r["mode"] == mode]
                       for mode in sorted({r["mode"] for r in group})})
        table[arm] = {label:summarize(selected) for label,selected in strata.items() if selected}
    (output/"cross-hardware-summary.json").write_text(json.dumps(table,indent=2)+"\n")
