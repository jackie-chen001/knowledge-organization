#!/usr/bin/env python3
"""Tiny SFT data audit: duplicates, eval leakage (char 3-gram), length stats, labels.

Run with built-in sample:
    python3 data_audit.py
Or JSONL files with {"text": "...", "label": "..."}:
    python3 data_audit.py --train train.jsonl --eval eval.jsonl
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter


def ngrams(text: str, n: int = 3) -> set[str]:
    text = "".join(text.split())
    return {text[i:i + n] for i in range(max(0, len(text) - n + 1))}


def load_jsonl(path: str) -> list[dict]:
    data = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                data.append(json.loads(line))
    return data


def audit(train: list[dict], test: list[dict]) -> None:
    train_texts = [str(r.get("text", "")) for r in train]
    test_texts = [str(r.get("text", "")) for r in test]
    labels = Counter(str(r.get("label", "unlabeled")) for r in train)

    exact_dup = len(train_texts) - len(set(train_texts))
    lengths = sorted(len(t) for t in train_texts)
    p50 = lengths[len(lengths) // 2] if lengths else 0
    p95 = lengths[int(len(lengths) * 0.95) - 1] if lengths else 0

    test_grams = [(t, ngrams(t)) for t in test_texts]
    leaked = []
    for i, t in enumerate(train_texts):
        g = ngrams(t)
        for j, (tt, tg) in enumerate(test_grams):
            if g and tg:
                overlap = len(g & tg) / len(g)
                if overlap >= 0.8:
                    leaked.append((i, j, round(overlap, 2), t[:40]))
                    break

    print(f"train samples: {len(train)}, eval samples: {len(test)}")
    print(f"exact duplicate train rows: {exact_dup}")
    print(f"train length: min={min(lengths) if lengths else 0} p50={p50} p95={p95} max={max(lengths) if lengths else 0}")
    print(f"labels: {dict(labels)}")
    print(f"suspected eval leakage (char 3-gram overlap >= 0.8): {len(leaked)}")
    for item in leaked[:10]:
        print("  train_idx=%d eval_idx=%d overlap=%.2f text=%r" % item)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--train", default="")
    p.add_argument("--eval", default="")
    args = p.parse_args()
    if args.train and args.eval:
        train, test = load_jsonl(args.train), load_jsonl(args.eval)
    else:
        train = [
            {"text": "请把这句话翻译成英文：你好，世界。", "label": "translation"},
            {"text": "请把这句话翻译成英文：你好，世界。", "label": "translation"},
            {"text": "把订单状态改成已发货，并返回订单号。", "label": "tool"},
            {"text": "根据公司制度，上海出差住宿标准是多少？", "label": "qa"},
            {"text": "总结以下会议纪要的待办事项。", "label": "summary"},
        ]
        test = [
            {"text": "请把这句话翻译成英文：你好，世界！", "label": "translation"},
            {"text": "完全不同的测试样本：解释一下什么是 MVCC。", "label": "qa"},
        ]
    audit(train, test)


if __name__ == "__main__":
    main()
