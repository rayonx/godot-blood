#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../.." && pwd)"
export PATH="$HOME/.blood/bin:$PATH"
godot="${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}"
project="$here/project"
actual="$root/conformance/class_actual.tsv"
for generator in classes class_runner; do
    python3 -B "$root/gen/$generator.py"
done

mkdir -p "$project/bin" "$project/.godot"
cp "$root/conformance/oracle/"{oracle,fixtures,class_oracle}.gd "$project/"
printf 'res://class_runner.gdextension\n' >"$project/.godot/extension_list.cfg"
cd "$here"
BLOOD_JOBS=3 MALLOC_ARENA_MAX=1 blood build class_runner --emit cdylib -o "$project/bin/libclass_runner.so"

cp "$root/conformance/class_cases.tsv" "$project/"
work="$(mktemp -d)"
trap 'rm -r "$work"' EXIT
cp -r "$project" "$work/project"
mkdir "$work/home" "$work/tmp"

run_script() {
    local name="$1"
    shift
    env -i PATH="$PATH" USER="$USER" HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC \
        bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind "$work" "$work" --unshare-net --unshare-pid --die-with-parent \
        prlimit --core=1:1 timeout 300 "$godot" --headless "$@" >"$project/$name.log" 2>&1
}

leaks() {
    grep -oE '[0-9]+ (ObjectDB instances|RID allocations of type .*) (were|was) leaked' "$project/$1.log" | LC_ALL=C sort || true
}

run_script run_cases --path "$work/project" --script res://run_cases.gd -- "$work/project/class_cases.tsv" "$work/cases.out" &
cases=$!
run_script gdscript --path "$work/project" --script res://class_oracle.gd -- "$work/project/class_cases.tsv" "$work/gdscript.out" 0 &
gdscript=$!
run_script checks --verbose --path "$work/project" --script res://checks.gd -- unused unused &
checks=$!
status=0
wait "$cases" || status=1
wait "$gdscript" || status=1
wait "$checks" || status=1
if [ "$status" -ne 0 ]; then
    tail -n 30 "$project"/{run_cases,gdscript,checks}.log >&2
fi


{ printf 'id\tstatus\tresult\n'; cat "$work/cases.out"; } >"$actual"
grep -E '^(reference-counted|singletons|one |CLASS CHECKS|.*: (expected|messages|wrong|not freed|[0-9]+ references)|[0-9]+ bytes)' "$project/checks.log" || true
grep -qx 'CLASS CHECKS PASS' "$project/checks.log" || status=1
grep -E 'Leaked instance|leaked' "$project/checks.log" && status=1

if [ "$(leaks run_cases)" = "$(leaks gdscript)" ]; then
    echo "left behind by the engine itself, the same from Blood and GDScript: $(leaks run_cases | wc -l) kinds"
else
    echo "Blood and GDScript leave different objects behind:"
    diff <(leaks gdscript) <(leaks run_cases) || true
    status=1
fi

comparison="$(python3 -B "$root/conformance/compare.py" "$root/conformance/expected.tsv" --class-actual "$actual")" || status=1
grep -E '^\| (Group|Engine class|Instantiable|Singletons)|problems$|^[enqs]\.' <<<"$comparison"
exit "$status"
