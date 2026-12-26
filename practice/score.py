"""Check a two-order exercise against a predeclared set of pair identifiers."""

import argparse
import csv
import sys
from pathlib import Path

COLUMNS = ["pair", "first", "old", "new"]
COLORS = ("red", "blue")
MODELS = ("old", "new")
DEFAULT_DATA = Path(__file__).resolve().parents[1] / "data" / "pairs.csv"


def load_pairs(path, expected_pairs=20):
    """Return complete matched pairs or explain why the comparison cannot run."""
    if not 1 <= expected_pairs <= 100000:
        raise ValueError("组数应在 1 至 100000 之间。")
    expected = {f"{n:02d}" for n in range(1, expected_pairs + 1)}
    pairs = {}
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != COLUMNS:
            raise ValueError("表头应为 pair,first,old,new，且顺序固定。")
        for row in reader:
            line = reader.line_num
            if None in row or any(not row[k] for k in COLUMNS):
                raise ValueError(f"第 {line} 行有空项或列数不符。明确拒答请填 abstain。")
            pair, first = row["pair"], row["first"]
            if pair not in expected:
                raise ValueError(f"第 {line} 行组号 {pair} 不在计划内。")
            if first not in COLORS:
                raise ValueError(f"第 {line} 行的先后标记无效。")
            for model in MODELS:
                if row[model] not in (*COLORS, "abstain"):
                    raise ValueError(f"第 {line} 行的 {model} 回答未识别。")
            group = pairs.setdefault(pair, {})
            if first in group:
                raise ValueError(f"组 {pair} 重复了 {first} 在前的记录。")
            group[first] = row
    missing = [(pair, color) for pair in sorted(expected)
               for color in COLORS if color not in pairs.get(pair, {})]
    if missing:
        detail = "、".join(f"{n} 组的 {c}" for n, c in missing[:6])
        raise ValueError(f"缺少 {len(missing)} 条记录，包括 {detail} 在前的输入。")
    return dict(sorted(pairs.items()))


def evaluate(pairs):
    """Count exact matches, complete passes and abstentions separately."""
    scores = {}
    for name in MODELS:
        hits = {n: sum(records[c][name] == c for c in COLORS)
                for n, records in pairs.items()}
        abstain = sum(row[name] == "abstain" for g in pairs.values() for row in g.values())
        scores[name] = {"by_pair": hits, "correct": sum(hits.values()),
                        "passed": sum(h == 2 for h in hits.values()), "abstain": abstain}
    return scores


def report(pairs, scores):
    count = len(pairs)
    lines = []
    for key, label in (("old", "旧版"), ("new", "新版")):
        cur = scores[key]
        a, b = cur["correct"], cur["passed"]
        lines.append(f"{label}　单条 {a}/{2*count}（{a/(2*count):.1%}）　"
                     f"成对 {b}/{count}（{b/count:.1%}）　拒答 {cur['abstain']} 条")
    old, new = (scores[m]["by_pair"] for m in MODELS)
    for desc, prop in (("答对条数变化的组", lambda h: h),
                       ("成对通过状态变化的组", lambda h: h == 2)):
        changed = [p for p in pairs if prop(old[p]) != prop(new[p])]
        lines.append(desc + "　" + ("、".join(changed) if changed else "无"))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="复算红蓝按钮的单条与成对成绩。")
    parser.add_argument("csv", nargs="?", default=DEFAULT_DATA, type=Path)
    parser.add_argument("--pairs", type=int, default=20,
                        help="运行前规定的组数，默认按 01 至 20 检查。")
    args = parser.parse_args(argv)
    try:
        pairs = load_pairs(args.csv, args.pairs)
    except (OSError, ValueError, csv.Error) as exc:
        print("暂停比较。", exc, file=sys.stderr)
        return 2
    print(report(pairs, evaluate(pairs)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
