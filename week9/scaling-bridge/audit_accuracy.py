"""Reclassify valid scored requests without modifying the frozen metrics."""
import csv
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from larb_scaled.grading import normalise_answer

from analyze import load

NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
FRACTION = re.compile(rf"([+-]?)(?:\\(?:frac|dfrac|tfrac)\{{({NUMBER})\}}\{{({NUMBER})\}}|({NUMBER})/({NUMBER}))")
POWER = re.compile(r"(\d{1,12})\^(?:\{([+-]?\d{1,2})\}|([+-]?\d{1,2}))")
CATEGORIES = ("frozen_correct","mathematical_error","reasoning_closure","answer_limit",
              "formatting_only","extraction_failure","unresolved")


def numeric_value(value):
    if value is None:
        return None
    value = normalise_answer(value)
    if len(value) > 128:
        return None
    if re.fullmatch(NUMBER,value):
        return Fraction(value)
    match = FRACTION.fullmatch(value)
    if match:
        sign, tex_num, tex_den, slash_num, slash_den = match.groups()
        denominator = Fraction(tex_den or slash_den)
        if denominator:
            return (-1 if sign == "-" else 1)*Fraction(tex_num or slash_num)/denominator
    power = POWER.fullmatch(value)
    if power:
        base, brace_exp, plain_exp = power.groups()
        exponent = int(brace_exp or plain_exp)
        if int(base) or exponent >= 0:
            return Fraction(int(base))**exponent
    return None


def classify(row, reference):
    if row["correct"]:
        return "frozen_correct"
    if row["reason"] == "bad_close_count":
        return "reasoning_closure"
    if row["reason"] == "answer_cap":
        return "answer_limit"
    if not row["normal"]:
        return "unresolved"
    if row["extracted"] is None:
        return "extraction_failure"
    actual, expected = numeric_value(row["extracted"]), numeric_value(reference)
    if actual is None or expected is None:
        return "unresolved"
    return "formatting_only" if actual == expected else "mathematical_error"


def write_csv(path, rows):
    with path.open("w",newline="") as stream:
        writer = csv.DictWriter(stream,lineterminator="\n",fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main(workload, out, roots):
    questions = {row["question_id"]:row for b in json.loads(workload.read_text())["blocks"]
                 for row in b["questions"]}
    summaries, details = [], []
    for root in roots:
        for (block,arm),(summary,rows) in load(root).items():
            counts = Counter()
            for (qid,seed),row in rows.items():
                question = questions[qid]
                category = classify(row,question["answer"])
                counts[category] += 1
                details.append(dict(run=root.name, block=block, arm=arm, question_id=qid,
                    source=question["source"], seed=seed, category=category, reference=question["answer"],
                    extracted=row["extracted"], termination=row["reason"], frozen_correct=row["correct"],
                    numeric_correct=category in ("frozen_correct","formatting_only")))
            n = len(rows)
            assert sum(counts.values()) == n and counts["frozen_correct"] == summary["correct"]
            numeric = counts["frozen_correct"]+counts["formatting_only"]
            summaries.append(dict(run=root.name,block=block,arm=arm,n=n,
                **{key:counts[key] for key in CATEGORIES},numeric_correct=numeric,
                frozen_accuracy=counts["frozen_correct"]/n,numeric_accuracy=numeric/n))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/"accuracy-by-arm.csv",summaries)
    write_csv(out/"accuracy-by-request.csv",details)


if __name__ == "__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),[Path(p) for p in sys.argv[3:]])
