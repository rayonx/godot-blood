# Blood bindings for Godot 4

_**[API Docs]** | **[Concepts & Guide]** | **[Coming from gdext]** | **[Architecture]** | [Godot] | [Blood]_

**godot-blood** is a full GDExtension binding integrating the [Blood] programming language with [Godot] 4.

Write game code in Blood, compile it to a shared library, and load it directly in Godot. Classes registered from Blood appear in the editor and scene tree like native Godot classes, and GDScript can call their methods, read and edit their properties, and connect to their signals seamlessly.

Modelled on [godot-rust/gdext][gdext].

---

## Philosophy

`godot-blood` brings compiled performance and compile-time ownership checks to Godot 4 without garbage collection pauses or proc-macro magic:

- **Explicit, checkable ownership:** `RefCounted` classes and owning builtins (`GString`, `Array`, `Dictionary`, `Variant`, packed arrays) are Blood `linear` structs. Forgetting `.release()` is a compile-time error, not a runtime leak.
- **Explicit engine boundary:** Every function that crosses into Godot declares `needs { godot.Engine }`, keeping pure gameplay math cleanly separated from engine calls.
- **Plain-Blood registration:** Classes, methods, default arguments, hinted Inspector properties, signals, constants, enums, and typed hash-checked `on_<virtual>` callbacks are registered with ordinary Blood functions — no macros or build-time reflection hacks.
- **Oracle-proven parity:** Every generated builtin, utility, operator, property, and engine class binding is verified directly against Godot 4.7.2 itself (`29,256 / 29,256` calls match Godot with zero leaks).

---

## Motivating example

The following Blood snippet registers a `Player` class inheriting `Node2D`, overrides `_ready` and `_process` with typed hash-checked virtual helpers, exports a ranged Inspector property, registers a method with default arguments, emits a signal, and safely lends mutable state across a re-entrant engine call:

```blood
namespace game

pub struct Player {
    body: godot.Node2D
    speed: f64
    hitpoints: i64
}

const PLAYER: std.hot.BoxKey<Player> = godot.key<Player>()

fn Player.new() -> Player needs { godot.Engine } {
    Player {
        body: godot.Node2D.from_address(godot.this().pointer())
        speed: 120.0
        hitpoints: 100
    }
}

fn Player.ready(mut player: Player) needs { godot.Engine } {
    let body = player.body
    let marker = godot.Node2D.new()
    marker.as_node().set_name("Marker")
    godot.lend(mut player) { => body.as_node().add_child(marker) }
}

fn Player.process(mut player: Player, delta: f64) needs { godot.Engine } {
    let position = player.body.get_position()
    position.x += (player.speed * delta).to_f32()
    player.body.set_position(position)
}

fn Player.take_damage(mut player: Player, amount: i64, source: str) -> i64 needs { godot.Engine } {
    player.hitpoints -= amount
    let remaining = player.hitpoints
    godot.emit(mut player, "damaged", [godot.arg(remaining), godot.arg(source)])
    if remaining <= 0 {
        let body = player.body
        godot.lend(mut player) { => body.as_node().queue_free() }
    }
    remaining
}

@export("godot_blood_init")
pub fn init(get_proc_address: u64, handle: u64, initialization: u64) -> u8 needs { godot.Engine } {
    godot.run(get_proc_address, handle, initialization) { library =>
        library.class("Player", "Node2D", Player.new) { class =>
            class.key(PLAYER)
            godot.Node.on_ready(mut class, Player.ready)
            godot.Node.on_process(mut class, Player.process)
            class.property_hinted(
                "speed",
                godot.PROPERTY_HINT_RANGE,
                "0,500,1",
                { player => player.speed },
                { player, value => player.speed = value },
            )
            class.defaults([godot.arg("world")])
            class.method2("take_damage", "amount", "source", Player.take_damage)
            class.signal("damaged") { signal =>
                signal.argument<i64>("remaining")
                signal.argument<str>("source")
            }
        }
        library.startup() {
            godot.print("Player extension loaded")
        }
    }
}
```

Pair it with a `package.blood` that exports `godot_blood_init`:

```blood
Package {
    name: "game"
    version: "0.1.0"
    deps: [
        Dep { name: "godot", source: .Path { path: "../godot" }, allow_ffi: true }
        Dep { name: "godot_classes", source: .Path { path: "../classes" }, allow_ffi: true }
    ]
    ffi: Ffi { symbols: ["godot_blood_init"] }
}
```

---

## Benchmarks

Three workloads, each written in GDScript, Rust (`gdext`), and Blood (`godot-blood`), each producing the exact same checksum. Milliseconds, best of three runs; lower is better.

| Workload | GDScript | Rust (`gdext`) | Blood (`godot-blood`) |
|---|---:|---:|---:|
| `nearest`: 1,000 agents find their nearest neighbour, 20 ticks | 1,796 | 19.0 | 10.3 |
| `nodes`: set the position of 10,000 nodes, 200 frames | 524 | 152.9 | 71.9 |
| `bulk`: compute 10,000 positions per frame, hand over one array, 200 frames | 298 | 3.5 | 4.3 |

What the numbers say:

- **Pure computation:** Blood is ~175&times; faster than GDScript and ~1.85&times; faster than default `cargo build --release` Rust (`--opt 3` + `@overflow(wrap)` matches Rust's release wrapping semantics and lets LLVM auto-vectorize to AVX2 on Blood's default x86-64-v3 target; Rust compiled with `-C target-cpu=x86-64-v3` matches Blood at ~10.0 ms).
- **Many small engine calls:** Blood is ~7.3&times; faster than GDScript and ~2.1&times; faster than default Rust `gdext` (~26 ns per `Node2D.set_position`), using register-only fast-path `ptrcall`s, cached class `StringName` slots, and direct GDExtension function-pointer calls. Even against `gdext` with `safeguards-release-disengaged` (~77 ms), Blood leads.
- **Bulk data:** Blood is ~70&times; faster than GDScript using single-call `PackedVector2Array.from_slice` (available for all 9 POD `Packed*Array` types). Rust is ~0.7 ms faster here because `gdext` writes into Godot's CoW buffer via `as_mut_slice()`, whereas Blood keeps safe non-aliasing ownership and copies 80 KB per frame (~0.27 ms total across 200 frames).
- **Binding overhead:** Standalone Blood runs `nearest` in 10.7 ms and the compute half of `bulk` in 2.7 ms — the binding adds virtually zero overhead to computation.
- **GDScript &rarr; Blood call cost:** 99–126 ns with 1 class and 129–163 ns with 200 classes, vs. 121–131 ns for the same method in GDScript.

Rule of thumb for Blood game code: **compute in Blood and hand over arrays** (`Packed*Array.from_slice`). One engine call per object per frame still gives up most of the speedup compared to batching.

*(Measured on an AMD Ryzen 9 3950X Linux host with Godot 4.7.2 running headless via `bench/run.sh`.)*

---

## Development status & conformance proof

**Status:** Early / pre-1.0, targeting **Godot 4.7.2** and **Blood 0.0.23** on Linux x86-64.

The entire Godot 4.7.2 GDExtension surface is generated and proven at three progressively stricter levels:

1. **Resolve:** The running Godot engine returns a valid function pointer for every name and hash the binding requests (`17,420 / 17,420`).
2. **Call:** Blood invokes each function with sample arguments and compares the result against GDScript (`29,256 / 29,256` calls match Godot, zero leaks).
3. **Use:** Blood classes registered in a live Godot scene pass `57 / 57` integration checks (`_enter_tree`, `_ready`, `_process`, `_physics_process`, `_input`, `_exit_tree`, signals, hinted properties & groups, default arguments, `_notification`, `_to_string`, `RefCounted` virtual returns, Blood-extends-Blood inheritance, deferred self-destruction during `lend`, traps, and cross-thread guards).

### Conformance coverage (`conformance/`)

| Group | Total | Resolve | Call |
|---|---:|---:|---:|
| Utility functions | 114 | 114 | 103 |
| Builtin methods | 999 | 999 | 996 |
| Builtin constructors | 156 | 156 | 154 |
| Builtin destructors | 17 | 17 | n/a |
| Builtin operators | 749 | 749 | 724 |
| Builtin members | 62 | n/a | 62 |
| Builtin constants | 210 | n/a | 210 |
| Index and key reads | 24 | n/a | 24 |
| Builtin enum values | 24 | n/a | 24 |
| Calls with every optional argument omitted | 126 | n/a | 126 |
| Engine class methods (1,036 classes) | 16,822 | 15,385 | 11,782 |
| Engine class properties | 4,162 | n/a | 4,033 |
| Instantiable classes created | 912 | n/a | 808 |
| Singletons read | 41 | n/a | 19 |

- Of the 16,822 engine class methods, 15,385 are resolvable; the remaining 1,437 are virtual callbacks (1,380 exposed as typed, hash-checked `godot.<Class>.on_<virtual>` helpers across 105 classes).
- **Builtin & utility suite:** `6,955` calls recorded with no errors (`6,914` compared exact + `41` smoke-tested), zero memory leaks on repeated execution. The 41 non-exact exclusions are documented in [`conformance/exclusions.tsv`](conformance/exclusions.tsv).
- **Engine class suite:** `22,301` repeatable, `bwrap`-sandboxed calls match Godot (`19,977` value-compared + `2,324` error-free), including `3,857 / 4,083` settable properties set to a non-default sample value and read back changed, plus `39 / 41` singletons verified (the other 2 exist only inside the editor). Skipped cases are itemized with reasons in [`conformance/class_exclusions.tsv`](conformance/class_exclusions.tsv).
- **Out of scope:** GDScript language built-ins (`preload`, `range`, `len`, `assert`, etc. in `@GDScript`) are not exposed by GDExtension.

---

## Getting started

Read the **[API Docs]** and **[Concepts & Guide]** (or **[Coming from gdext]** if you already know Rust's `gdext`), and inspect the working scene example in [`demo/`](demo/).

### Requirements

- **Blood** 0.0.23
- **Clang** 16 or newer
- **Godot** 4.7.2
- **Python** 3.11 or newer (standard library only, for generators and docs)
- **Bubblewrap** (`bwrap`) for sandboxing the engine class conformance oracle and runner
- **Linux x86-64** (macOS arm64 untested; Android, iOS, and Web are unsupported because Blood 0.0.23 cannot target them)
- **Cargo** (optional, only for the Rust reference in `bench/`)

### Commands

Run from the repository root. Pass `GODOT=/path/to/godot` if your Godot 4.7.2 binary is not at `$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64`.

| Command | Does |
|---|---|
| `demo/run.sh` | Builds the demo library and runs 4 checks in Godot: GDScript calls, a Blood class in a 30-frame scene (`57 / 57` checks), a trap inside a method, and cross-thread safety |
| `python3 -B gen/docs.py` | Generates the offline API documentation site in `docs/` (open `docs/index.html`) and verifies all internal links and anchors |
| `python3 -B gen/api.py` | Loads `api/4.7.2/extension_api.json` and verifies all API counts |
| `demo/call_cost/run.sh 200 keys` | Measures GDScript &rarr; Blood call overhead with 200 registered classes |
| `bench/run.sh` | Builds and runs GDScript, Rust (`gdext`), and Blood benchmarks, verifies checksums, writes `bench/results.json` |
| `conformance/runner/run.sh` | Rebuilds and runs the 6,955-call builtin/utility conformance suite and leak check |
| `conformance/class_runner/run.sh` | Builds (~1.43 GB peak RAM) and runs the 22,301-call sandboxed engine class conformance suite |
| `conformance/run_oracle.sh` | Regenerates builtin/utility oracle cases and records `conformance/expected.tsv` |
| `conformance/run_class_oracle.sh` | Regenerates engine class oracle baseline in `conformance/class_expected.tsv` (~4 min, `bwrap` sandboxed) |
| `python3 -B conformance/compare.py conformance/actual.tsv --resolved conformance/resolved.tsv --class-actual conformance/class_actual.tsv` | Prints the combined coverage table |

---

## Repository layout

| Folder | Holds |
|---|---|
| `api/4.7.2/` | Godot 4.7.2 dumps: `extension_api.json` (with docs) and `gdextension_interface.h` |
| `gen/` | Stdlib-only Python generators for Blood bindings, C glue, conformance runners, and HTML docs (`gen/docs.py`) |
| `godot/` | The `godot` Blood package: runtime library, builtins, globals, `Object`, and C glue |
| `classes/` | The `godot_classes` Blood package: all 1,035 generated engine classes |
| `demo/` | Working Blood extension library and Godot scene test suite |
| `conformance/` | GDScript oracle, test cases, Blood runners, exclusions, and coverage report |
| `bench/` | GDScript, Rust (`gdext`), and Blood benchmark workloads and harness |
| `docs/` | Generated offline HTML API reference (gitignored; built via `python3 -B gen/docs.py` and deployed to GitHub Pages) |
| `workspace.blood` | Blood workspace joining `godot` and `demo` |

---

## Known problems & limits

- **Godot 4.7.2 editor import bug:** Godot 4.7.2 aborts on first editor import when an extension registers classes (`godot#111645`, fixed upstream in PR #126531). The C glue works around this by unregistering classes just before the faulty step in editor mode; one edge case remains when an editor plugin holds a Blood object on editor exit.
- **Freed manual handles:** Manually managed handles (`Node`, `Object`, etc.) do not check liveness on every call. Using a freed handle — including passing it to `godot.is_instance_valid` — can crash the game. Store `get_instance_id()` and check `godot.is_instance_id_valid(id)` or re-acquire with `Object.from_instance_id(id)`.
- **Traps:** After a Blood trap inside a callback, that object becomes unusable and live Godot values in the trapped frame leak; other objects continue working.
- **Threads:** A Blood instance may only be used on the thread that created it.
- **Editor execution:** Blood classes register as runtime classes (no `#[class(tool)]` mode yet).
- **Virtual callbacks:** Prefer generated `godot.<Class>.on_<virtual>` helpers over raw `class.virtual0..10`, which are not hash-checked.
- **Not built yet:** Bitfield flag registration, dynamic `_get`/`_set`/`_get_property_list` property hooks, typed signal emitters, and hot reload.
- **Undocumented getters:** 27 Godot properties have a getter omitted from Godot's API dump; read them with `object.get("name")`.

---

## License

`godot-blood` is licensed under the **[MIT License](LICENSE)** — free to use in open-source and commercial games with no copyleft restrictions.

### Third-party

`api/4.7.2/gdextension_interface.h`, `godot/glue/gdextension_interface.h`, `api/4.7.2/extension_api.json`, and the generated API descriptions in `docs/` derive from Godot Engine (MIT License). See [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) for the full notice.

---

## Contributing

Contributions and bug reports are welcome. Please keep these project rules in mind:

- **No comments in code:** Applies to Blood, C, Python, GDScript, shell, YAML, CSS, JS, and generated files.
- **Documentation:** Hand-written project docs live in `README.md` and [`ARCHITECTURE.md`](ARCHITECTURE.md); API docs in `docs/` are generated by `gen/docs.py`.
- **Never hand-edit generated files:** Change the generator in `gen/` and re-run it.
- **Pinned toolchain:** Pin Blood 0.0.23 and the Godot 4.7.2 dump until an explicit upgrade.

[API Docs]: https://ray.computer/godot-blood/
[Concepts & Guide]: https://ray.computer/godot-blood/concepts.html
[Coming from gdext]: https://ray.computer/godot-blood/concepts.html#coming-from-gdext
[Architecture]: ARCHITECTURE.md
[Godot]: https://godotengine.org
[Blood]: https://github.com/anomalyco/blood
[gdext]: https://github.com/godot-rust/gdext
