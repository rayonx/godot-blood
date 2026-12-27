#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../.." && pwd)"
export PATH="$HOME/.blood/bin:$PATH"
godot="${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}"
project="$here/project"
cases="$root/conformance/cases.tsv"
resolved="$root/conformance/resolved.tsv"
actual="$root/conformance/actual.tsv"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

for generator in glue values builtin runner; do
    python3 -B "$root/gen/$generator.py"
done

cd "$here"
mkdir -p "$project/bin" "$project/.godot"
cp "$root/conformance/oracle/oracle.gd" "$project/oracle.gd"
blood build runner --emit cdylib -o "$project/bin/librunner.so"
printf 'res://runner.gdextension\n' >"$project/.godot/extension_list.cfg"
rm -f "$resolved" "$actual"

type_names="$(tail -n +2 "$project/samples.tsv" | cut -f1 | sort -u | paste -sd '|')|Object"
steps=()
start_script() {
    local name="$1" marker="$2"
    shift 2
    steps+=("$name:$marker:$1")
    prlimit --core=1:1 timeout --kill-after=10 300 "$godot" --headless --verbose --path "$project" --script "res://$name.gd" -- "$@" >"$work/$name" 2>&1 &
    pids[$name]=$!
}

declare -A pids
start_script resolve RESOLVE "$root/conformance/resolve.tsv" "$resolved"
start_script round_trip "ROUND TRIP" none
start_script call CALL "$cases" "$actual"
start_script extra EXTRA "$cases"
start_script leaks LEAKS "$cases"

status=0
fail() {
    echo "$1"
    status=1
}
for step in "${steps[@]}"; do
    IFS=: read -r name marker _ <<<"$step"
    code=0
    wait "${pids[$name]}" || code=$?
    echo
    echo "== $name"
    grep -Ev '^Orphan StringName: ' "$work/$name" || true
    [ "$code" -eq 0 ] || fail "$name exited with $code"
    grep -qx "$marker PASS" "$work/$name" || fail "$name did not print $marker PASS"
    if grep -Ev "^Orphan StringName: ($type_names) " "$work/$name" | grep -Ei 'leaked|crash|orphan'; then
        fail "$name leaked or crashed"
    fi
done

echo
python3 -B "$root/conformance/compare.py" "$actual" --resolved "$resolved" || fail "Blood and Godot disagree"
[ "$status" -eq 0 ] && echo "RUNNER PASS" || echo "RUNNER FAIL"
exit "$status"
