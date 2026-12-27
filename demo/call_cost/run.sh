#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$HOME/.blood/bin:$PATH"
godot="${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}"
package="${GODOT_PACKAGE:-$here/../../godot}"
classes="${1:-1}"
keys="${2:-keys}"

target="$(mktemp -d)"
trap 'rm -rf "$target"' EXIT
cp -r "$package" "$target/godot"
python3 -B "$here/generate.py" "$target" "$classes" "$keys"
cd "$target"
blood build call_cost --emit cdylib -o "$target/project/bin/libcall_cost.so" >/dev/null

echo "$classes classes with 20 methods each, $keys"
prlimit --core=1:1 timeout 120 "$godot" --headless --path "$target/project" --script res://call_cost.gd | grep ' ns '
echo "load average $(cut -d' ' -f1 /proc/loadavg)"
