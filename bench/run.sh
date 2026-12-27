#!/usr/bin/env bash
set -euo pipefail

export PATH="$HOME/.blood/bin:$PATH"
bench="$(cd "$(dirname "$0")" && pwd)"
godot="${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}"
raw="$bench/build/raw.txt"

mkdir -p "$bench/build"
(cd "$bench/blood" && blood build --opt 3 -o "$bench/build/bench_blood")
(cd "$bench/binding" && blood build bench_binding --emit cdylib --opt 3 -o "$bench/build/libbench_binding.so")
(cd "$bench/rust" && CARGO_TARGET_DIR="$bench/rust/target" cargo build --release --locked -j 4)

{
	echo "GODOT $(timeout 30 "$godot" --version)"
	echo "BLOOD $(blood --version)"
} > "$raw"

for _ in 1 2 3; do
	for variant in gdscript blood_standalone rust_gdext blood_binding; do
		echo "LOAD $variant $(python3 -c 'import os; print(os.getloadavg()[0])')" >> "$raw"
		if [ "$variant" = blood_standalone ]; then
			timeout 120 "$bench/build/bench_blood" >> "$raw"
		else
			prlimit --core=1:1 timeout 120 "$godot" --headless --path "$bench/project" -s driver.gd -- "$variant" >> "$raw"
		fi
	done
done

python3 "$bench/report.py" "$raw" "$bench/results.json"
