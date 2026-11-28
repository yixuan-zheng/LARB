"""Build the same blocks, assignment draws and generation seeds for both GPUs."""
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

SOURCES = ("gsm8k", "math", "omni")
SEEDS = (151, 411)


def build(archive, reference):
    candidates = [q for block in archive["blocks"] for q in block["questions"]]
    assert len(candidates) == len({q["question_id"] for q in candidates}) == 72
    subsets = []
    for i, seed in enumerate(SEEDS):
        rng = random.Random(seed)
        ordering = random.Random(991001 + i)
        shuffle = random.Random(992151 + i)
        block = []
        for source in SOURCES:
            rows = [dict(q) for q in candidates if q["source"] == source][i*12:(i+1)*12]
            assert len(rows) == 12
            modes = [q["selected"] for q in rows]
            shuffled = modes.copy()
            shuffle.shuffle(shuffled)
            assert Counter(modes) == Counter(shuffled)
            for q, mode in zip(rows, shuffled, strict=True):
                q["shuffle_mode"] = mode
            block.extend(rows)
        ordering.shuffle(block)
        for j, row in enumerate(block):
            row.update(coin=2 if rng.random() < .4 else 1, generation_seed=995000+i*1000+j)
        subsets.append(dict(id=f"block-{i+1}", coin_seed=seed, questions=block))
    calibration = reference["calibration"]
    assert len(calibration) == 12
    assert {q["question_id"] for q in calibration}.isdisjoint(q["question_id"] for q in candidates)
    return dict(blocks=subsets, calibration=calibration, coin_high_probability=.4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replication", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    payload = args.replication.read_bytes()
    reference = args.reference.read_bytes()
    frozen = build(json.loads(payload), json.loads(reference))
    frozen.update(replication_sha256=hashlib.sha256(payload).hexdigest(),
                  reference_sha256=hashlib.sha256(reference).hexdigest())
    args.output.write_text(json.dumps(frozen, indent=2)+"\n")
