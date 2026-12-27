import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RUNS = 3
WORKLOADS = ["nearest", "nodes", "bulk"]
VARIANTS = {
    "gdscript": ("GDScript", WORKLOADS),
    "blood_standalone": ("Blood standalone, no engine, no binding overhead", ["nearest", "bulk"]),
    "rust_gdext": ("Rust through gdext", WORKLOADS),
    "blood_binding": ("Blood through the binding", WORKLOADS),
}
OPTIONAL = {"blood_binding"}


def main(raw_path, results_path):
    versions = {}
    loads = defaultdict(list)
    times = defaultdict(list)
    checksums = defaultdict(set)
    skipped = {}
    for line in Path(raw_path).read_text().splitlines():
        kind, _, rest = line.partition(" ")
        if kind in ("GODOT", "BLOOD"):
            versions[kind] = rest
        elif kind == "LOAD":
            variant, load = rest.split()
            loads[variant].append(float(load))
        elif kind == "SKIP":
            variant, reason = rest.split(" ", 1)
            skipped[variant] = reason
        elif kind == "BENCH":
            variant, workload, checksum, ms = rest.split()
            times[workload, variant].append(float(ms))
            checksums[workload, variant].add(int(checksum))

    errors = [f"{v} was skipped: {r}" for v, r in skipped.items() if v not in OPTIONAL]
    results = []
    rows = []
    for workload in WORKLOADS:
        expected = checksums[workload, "gdscript"]
        baseline = min(times[workload, "gdscript"], default=None)
        for variant, (label, workloads) in VARIANTS.items():
            if workload not in workloads or variant in skipped:
                continue
            runs = times[workload, variant]
            found = checksums[workload, variant]
            if len(runs) != RUNS:
                errors.append(f"{workload} {variant}: {len(runs)} of {RUNS} runs reported")
                continue
            matches = len(found) == 1 and found == expected
            if not matches:
                errors.append(f"{workload} {variant}: checksum {sorted(found)}, GDScript {sorted(expected)}")
            best = min(runs) if matches else None
            median = statistics.median(runs) if matches else None
            results.append({
                "workload": workload,
                "variant": variant,
                "best_ms": best,
                "median_ms": median,
                "checksum": min(found) if len(found) == 1 else sorted(found),
                "godot_version": None if variant == "blood_standalone" else versions["GODOT"],
                "blood_version": versions["BLOOD"] if variant.startswith("blood") else None,
                "load_average": loads[variant],
            })
            name = f"{workload} (compute only)" if (workload, variant) == ("bulk", "blood_standalone") else workload
            cells = f"{best:.2f} | {median:.2f} | {baseline / best:.1f}x" if matches else "checksum differs | - | -"
            rows.append(f"| {name} | {label} | {cells} |")

    Path(results_path).write_text(json.dumps(results, indent=2) + "\n")
    print("\n| Workload | Variant | Best ms | Median ms | Speed vs GDScript |")
    print("|---|---|---|---|---|")
    print("\n".join(rows))
    every_load = [load for variant_loads in loads.values() for load in variant_loads]
    print(f"\n1-minute load average during the runs: {min(every_load):.1f} to {max(every_load):.1f}")
    for variant, reason in skipped.items():
        print(f"Skipped {VARIANTS[variant][0]}: {reason}")
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    return 1 if errors else 0


sys.exit(main(*sys.argv[1:]))
