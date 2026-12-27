import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "gen"))

import api as model
import cases as generated
import class_cases

GROUPS = {
    "u": "Utility functions",
    "m": "Builtin methods",
    "c": "Builtin constructors",
    "o": "Builtin operators",
    "e": "Engine class methods",
    "x": "Builtin destructors",
    "p": "Builtin members",
    "k": "Builtin constants",
    "i": "Builtin index and key reads",
    "v": "Builtin enum values",
    "d": "Functions with defaults left out",
}
CLASS_GROUPS = {
    "q": "Engine class properties",
    "n": "Instantiable classes created",
    "s": "Singletons read",
}
RESOLVABLE = "umcoex"
CALLABLE = "umcopkivd"
CLASS_CALLABLE = "eqns"


def read_table(path, width, *, header=True):
    lines = path.read_text(encoding="utf-8").removesuffix("\n").split("\n")
    rows = {}
    for number, line in enumerate(lines, 1):
        if header and number == 1:
            continue
        cells = line.split("\t")
        if len(cells) != width:
            sys.exit(f"{path}:{number}: expected {width} columns, got {len(cells)}")
        if cells[0] in rows:
            sys.exit(f"{path}:{number}: duplicate id {cells[0]}")
        rows[cells[0]] = cells[1:]
    return rows


def function_of(case):
    return case.rpartition(".")[0]


def names_of(case):
    name, _, number = case.rpartition(".")
    return {name, f"d.{name}"} if number.startswith("default") else {name}


def compare_calls(expected, actual):
    problems = []
    failed = set()
    compared = set()
    for case, want in expected.items():
        got = actual.get(case)
        if want[0] == "error":
            problems.append(f"{case}: the oracle recorded an error: {want[1]}")
        elif got is None:
            problems.append(f"{case}: missing from actual")
        elif got != want:
            problems.append(f"{case}: expected {' '.join(want)}, got {' '.join(got)}")
        else:
            if want[0] == "ok":
                compared |= names_of(case)
            continue
        failed |= names_of(case)
    problems += [f"{case}: not in expected" for case in actual if case not in expected]
    return compared - failed, problems


def compare_resolve(wanted, resolved):
    if resolved is None:
        return set(), []
    good = {name for name in wanted if resolved.get(name) == ["ok"]}
    return good, [f"{name}: did not resolve" for name in wanted if name not in good]


def group_totals():
    api = model.load()
    counts = model.counts(api)
    resolve = read_table(ROOT / "resolve.tsv", 7)
    cases = read_ids(ROOT / "cases.tsv")
    return {
        "u": counts["utility functions"],
        "m": counts["builtin methods"],
        "c": counts["builtin constructors"],
        "o": counts["builtin operators"],
        "e": counts["engine methods"],
        "x": sum(name.startswith("x.") for name in resolve),
        "p": counts["builtin members"],
        "k": counts["builtin constants"],
        "i": len({function_of(case) for case in cases if case.startswith("i.")}),
        "v": sum(len(e.values) for b in api.builtins for e in b.enums),
        "d": len(generated.required_counts(api)),
    }, resolve


def read_ids(path):
    return [line.split("\t", 1)[0] for line in path.read_text(encoding="utf-8").splitlines()[1:]]


def compare_classes(actual):
    expected = read_table(ROOT / "class_expected.tsv", 3)
    lines = (ROOT / "class_cases.tsv").read_text(encoding="utf-8").removesuffix("\n").split("\n")[1:]
    rows = [line.split("\t") for line in lines]
    if set(expected) != {row[0] for row in rows}:
        sys.exit("class_expected.tsv and class_cases.tsv hold different cases, run run_class_oracle.sh")
    called, problems = compare_calls(expected, actual)
    passed = {case for case, want in expected.items() if want[0] == "ok" and actual.get(case) == want}
    api = model.load()
    reads = class_cases.property_reads(class_cases.Classes(api))
    case_of = {(row[2], row[3], row[9], tuple(row[10:])): row[0] for row in rows if row[8] == "result"}
    properties = {f"q.{name}": case_of.get(read) for name, read in reads.items()}
    called |= {name for name, case in properties.items() if case in passed}
    singletons = {f"s.{name}": {row[0] for row in rows if row[9] == f"@{name}"} for name in api.singletons}
    called |= {name for name, cases in singletons.items() if cases and cases <= passed}
    kept = {function_of(case) for case in expected}
    excluded = {function_of(case) for case in read_table(ROOT / "class_exclusions.tsv", 2) if case[0] in "en"} - kept
    excluded |= {name for name, case in properties.items() if case is None}
    excluded |= {name for name, cases in singletons.items() if not cases}
    totals = {"q": len(reads), "n": sum(c.is_instantiable for c in api.classes), "s": len(singletons)}
    return called, problems, excluded, totals, len(expected)


def by_group(names):
    groups = defaultdict(int)
    for name in names:
        groups[name[0]] += 1
    return groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("actual", type=Path)
    parser.add_argument("--resolved", type=Path)
    parser.add_argument("--class-actual", type=Path)
    options = parser.parse_args()

    expected = read_table(ROOT / "expected.tsv", 3)
    if set(expected) != set(read_ids(ROOT / "cases.tsv")):
        sys.exit("expected.tsv and cases.tsv hold different cases, run run_oracle.sh")
    excluded = set(read_table(ROOT / "exclusions.tsv", 2))
    totals, wanted = group_totals()
    called, problems = compare_calls(expected, read_table(options.actual, 3))
    resolved, unresolved = compare_resolve(wanted, read_table(options.resolved, 2) if options.resolved else None)

    groups, callable_groups, case_count = GROUPS, CALLABLE, len(expected)
    if options.class_actual:
        class_called, class_problems, class_excluded, class_totals, class_count = compare_classes(read_table(options.class_actual, 3))
        called |= class_called
        problems += class_problems
        excluded |= class_excluded
        totals |= class_totals
        groups, callable_groups, case_count = GROUPS | CLASS_GROUPS, CALLABLE + CLASS_CALLABLE, case_count + class_count

    call_counts, resolve_counts, excluded_counts = by_group(called), by_group(resolved), by_group(excluded)
    coverage = {}
    print("| Group | Total | Resolve | Call |")
    print("|---|---|---|---|")
    for key, title in groups.items():
        resolve = resolve_counts[key] if key in RESOLVABLE and options.resolved else None
        call = call_counts[key] if key in callable_groups else None
        coverage[title] = {"total": totals[key], "resolve": resolve, "call": call, "excluded": excluded_counts[key]}
        resolve_text = "n/a" if key not in RESOLVABLE else "not run" if resolve is None else f"{resolve:,}"
        call_text = "n/a" if key == "x" else "not run" if call is None else f"{call:,}"
        print(f"| {title} | {totals[key]:,} | {resolve_text} | {call_text} |")
    (ROOT / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n", encoding="utf-8")

    problems += unresolved
    print(f"\n{case_count} cases, {len(problems)} problems")
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
