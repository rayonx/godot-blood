#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$HOME/.blood/bin:$PATH"
godot="${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}"
project="$here/project"

cd "$here"
blood check --all-errors
mkdir -p "$project/bin" "$project/.godot"
blood build demo --emit cdylib -o "$project/bin/libdemo.so"

printf 'res://demo.gdextension\n' >"$project/.godot/extension_list.cfg"

run_script() {
    output="$(prlimit --core=1:1 timeout 120 "$godot" --headless --verbose --fixed-fps 60 --path "$project" --script "res://$1.gd" 2>&1)" || {
        printf '%s\n' "$output"
        exit 1
    }
    printf '%s\n' "$output"
    grep -qx "$2 PASS" <<<"$output"
    if grep -Eiq 'leaked|crash|orphan' <<<"$output"; then
        exit 1
    fi
}

run_clean() {
    run_script "$@"
    if grep -q 'ERROR' <<<"$output"; then
        exit 1
    fi
}

run_clean probe PROBE
grep -q 'sin(0.5) = 0.479425538604203' <<<"$output"
run_clean scene SCENE
run_script trap TRAP
grep -q 'trap: integer_overflow in demo:demo.BloodProbe.add at demo/demo.blood' <<<"$output"
run_script thread THREAD
echo 'DEMO PASS'
