#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
godot="${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}"
out="$root/conformance"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

report() {
    sed '1,/^oracle report$/d' "$work/stdout"
}

python3 -B "$root/gen/api.py" > /dev/null
python3 -B "$root/gen/cases.py"

if ! timeout --kill-after=10 300 "$godot" --headless --path "$out/oracle" --script oracle.gd -- "$out/cases.tsv" "$work/expected.tsv" > "$work/stdout" 2> "$work/stderr"; then
    report
    tail -n 20 "$work/stderr"
    echo "oracle failed" >&2
    exit 1
fi
report

if ! cmp -s <(cut -f1 "$out/cases.tsv") <(cut -f1 "$work/expected.tsv"); then
    echo "expected.tsv does not hold exactly the cases in cases.tsv" >&2
    exit 1
fi
mv "$work/expected.tsv" "$out/expected.tsv"
