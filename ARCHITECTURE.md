# Architecture

## How Godot loads a Blood library

Godot's extension system, GDExtension, is a C interface made of function pointers.

```mermaid
flowchart TD
    A[".gdextension file names the library and its entry symbol"] --> B["Godot loads the shared library"]
    B --> C["Godot calls the entry symbol with a lookup function"]
    C --> D["C glue looks up the 179 interface functions by name and stores them"]
    D --> E["Godot calls back at each startup level"]
    E --> F["Blood registers its classes and methods"]
    F --> G["GDScript and scenes use the Blood classes"]
```

The entry symbol receives three things: a lookup function, a handle for this library, and a struct to fill with startup and shutdown callbacks. The exact signature is `GDExtensionInitializationFunction` in `api/4.8/gdextension_interface.h`.

## Layers

```mermaid
flowchart LR
    API["api/ engine dumps"] --> GEN["gen/ generator"]
    GEN --> GLUE["godot/glue C glue"]
    GEN --> WRAP["godot/ generated Blood wrappers"]
    CORE["godot/ hand-written Blood core"] --> LIB["user library in Blood"]
    WRAP --> LIB
    GLUE --> LIB
    LIB --> GODOT["Godot"]
```

| Layer | Written by | Job |
|---|---|---|
| Engine dumps | Godot | The single source of truth for names, hashes, sizes and signatures |
| Generator | hand, Python | Turns the dumps into C glue and Blood wrappers |
| C glue | generator, plus a small hand-written core | Owns every C function pointer |
| Blood core | hand | Value types, ownership, conversions, class registration |
| Blood wrappers | generator | One typed function per utility function, builtin method and engine method |
| User library | the game developer | Game code |

## Decision: the C glue owns every function pointer

Blood code never holds or calls a C function pointer. The C glue stores them and exposes plain named C functions that Blood imports.

Why:

- Every call into Godot goes through a function pointer fetched at runtime. Blood can call a raw C function pointer, but only inside `std.Unsafe`, which helper functions cannot open themselves, and exported functions may not depend on such calls. Blood's own function type cannot carry the engine dependency either.
- Godot funnels all calls through a few uniform shapes, so the glue stays small. It needs one function per interface function (179) and one per call shape below. It does not grow with the number of engine methods.
- Blood can compile C files listed in the package manifest, so the glue ships inside the `godot` package with no extra build step.

Call shapes the glue forwards:

| Shape | Used for |
|---|---|
| utility call | the 114 utility functions |
| builtin method call | the 1,000 builtin type methods |
| constructor call | the 156 builtin constructors |
| destructor call | the 17 builtin types that own memory |
| operator call | the 751 builtin operators |
| member get and set, indexed get and set, keyed get and set | builtin members and indexing |
| method bind call | the 17,205 engine class methods |

Each generated Blood wrapper fetches its function once by name and hash, caches the handle, and calls the matching glue function with pointers to its arguments and to its return slot.

Cached function handles live in the glue, in numbered `_Atomic` slots accessed with acquire/release ordering (`methods[]`, `tags[]`, `singletons[]`, `utilities[]`, and `handles[]`), so concurrent lazy lookups from Godot worker threads do not race. Blood has no mutable globals to keep them in.

## Calls from Godot into Blood

The entry symbol must be a Blood export in the game's own package. Symbols defined in the bundled C glue, and exports from a dependency package, are dropped from the built library.

That one export is the whole boundary. It is used in two ways:

1. Godot calls it once at load with the lookup function. Blood passes it to the glue, which stores the interface and registers the startup callbacks.
2. For every later event the glue calls the same export again with an event handle. The event says what happened: register, create an instance, free it, call a method, or startup.

The game describes its library in one block:

```blood
const PLAYER: std.hot.BoxKey<Player> = godot.key<Player>()

@export("godot_blood_init")
pub fn init(get_proc_address: u64, handle: u64, initialization: u64) -> u8 needs { godot.Engine } {
    godot.run(get_proc_address, handle, initialization) { library =>
        library.class("Player", "Node2D", { => Player { speed: 100.0, health: 3 } }) { class =>
            class.key(PLAYER)
            godot.Node.on_process(mut class, Player.process)
            class.property("speed", { player => player.speed }, { player, value => player.speed = value })
            class.method1("hit", "damage", Player.hit)
            class.signal("health_changed") { signal => signal.argument<i64>("health") }
            class.constant("MAX_HEALTH", 3)
        }
        library.startup() { godot.print("Blood says hello") }
    }
}
```

The same block runs for every event. The glue packs the event into the third argument: the kind of event, the class index and the member index. Each `library.class` line counts down and only the matching class runs its description, and inside it each member line counts down the same way. On a register event the matching line registers itself with Godot, and the glue repeats the event with the next index until a class or member reports nothing left. Classes and members are numbered in the order the block lists them.

Why it works this way: Blood has no mutable globals for a dispatch table, stored function values cannot depend on the engine, and Blood has no user-defined derives. Argument and return types come from the Blood method's own signature.

What a class can register:

| Line | Registers |
|---|---|
| `method0` to `method10` | A method with that many arguments, with or without a result |
| `static0` to `static10` | A static method |
| `defaults` | Trailing default argument values for the immediately following `method*` or `static*` |
| `godot.<Class>.on_<virtual>` | A typed, hash-validated engine callback (1,390 generated across 105 classes), using `gb_ref_get_object` / `gb_ref_set_object` for `RefCounted` parameters and returns |
| `virtual0` to `virtual10` | A raw untyped engine callback by name |
| `notification`, `to_string` | `GDExtensionClassCreationInfo6` hooks for `_notification` (respecting normal/reversed inheritance order) and `_to_string` |
| `property`, `read_only_property`, `property_hinted`, `read_only_property_hinted` | A property with optional `PropertyHint`, hint string, `PropertyUsageFlags`, and class name |
| `property_group`, `property_subgroup` | Inspector property group and subgroup headers |
| `signal` | A signal with named, typed arguments |
| `constant`, `enum_value` | An integer constant or enum value |

Of the 1,449 engine callbacks, 1,390 have arguments Blood can type. The other 59 pass raw C pointers, which Blood sees as an address.

Inside a method:

- `godot.this()` is the object's own engine handle. It also works in the constructor.
- `godot.emit(mut instance, "name", [godot.arg(value)])` emits a signal. A handler may read, change or call the sender while the signal runs.
- `godot.lend(mut instance) { ... }` does the same for any other engine call that may call back into the instance (for example `add_child` when `_notification` is registered). Each `Instance` tracks `active_calls` and `pending_free`: if Godot frees the instance during a re-entrant callback, `class_free` immediately nulls `instance->object` (so `godot.this().is_null()` becomes true) and defers dropping the Blood boxes until the outermost call unwinds, preventing use-after-free and double-free.
- `godot.with_parent { parent => ... }` reaches the parent's state when a Blood class extends a Blood class, like `super()`. The nearest override of a method wins.
- An object that the method creates and also releases must be returned as `godot.Variant.from(object.as_object())`, so the Variant keeps it alive.

The class key is one constant plus the `class.key(...)` line. With it a call finds the instance's state directly. Without it the call still works but costs about 60 ns more. Blood has no generic constants, so the library cannot add the key by itself.

Cost of one call from GDScript into Blood, loop included, in nanoseconds. Lower is better. A plain GDScript method took 121 to 131 on the same busy machine.

| | 1 class | 200 classes |
|---|---|---|
| Without a class key | 163 to 183 | 178 to 212 |
| With a class key | 99 to 126 | 129 to 163 |

Write one describe function per class and call each from the block. The compiler rejected a single function that described 30 or more classes of 20 methods. Split up, 200 classes build in 12 to 19 seconds.

Generated `godot.<Class>.on_<virtual>` helpers check callback names, argument/return types, `RefCounted` ref-pointer marshalling, and GDExtension virtual signature hashes in `find_virtual`. Raw `virtual0`..`virtual10` callbacks remain unchecked for custom or pointer-bearing virtuals.

Blood classes do not run inside the editor. This matches gdext's default.

Instances live in boxes owned by Blood. Godot holds the box handle and passes it back on each call.

## Value types

Godot's builtin types are fixed-size values. Sizes come from the `float_64` build configuration in the dump, which matches the official 64-bit single-precision builds.

| Kind | Examples | In Blood |
|---|---|---|
| Plain data | `Vector2` (8 bytes), `Vector3` (12), `Color` (16), `Transform3D` (48) | C-layout struct with real fields, copied freely |
| Owns memory | `String` (8), `StringName` (8), `Array` (8), `Dictionary` (8), packed arrays (16), `Callable` (16) | Linear struct around an array of 64-bit words, released explicitly through Godot's destructor |
| Any value | `Variant` (24) | Opaque, with conversions to and from every other type |
| Object reference | `Node`, `RefCounted` | A handle. Reference-counted objects adjust their count through Godot |

Seventeen builtin types have destructors. Blood has no hook that runs when a value leaves scope, so these types are linear: `defer X.release(move x)` releases them, and forgetting is a compile error. Linear structs cannot cross into C, so each one wraps a word array and passes that.

`String` is a reserved word in Blood. Godot's string type is `GString`.

Blood traits cannot declare a dependency on the engine, so conversions between Godot and Blood values go through a plain `Value` enum and a `Convert` trait. `Value` has two cases: `Words`, eight 64-bit words that hold any builtin type, and `Text`. A new type needs no change in the core. `Convert` and `Value` are shared contracts: add to them, never reshape them.

`Variant` converts generically: `Variant.from(value)` and `variant.to<T>()`.

A method called by Godot borrows its arguments, and the library releases them afterwards. To keep or return an owning value, call `retain()`, which makes a new reference.

An engine object is a `godot.Object`: a copyable handle that holds the object's address.

The dump misleads for `Basis`. It lists `x`, `y`, `z` at offsets 0, 12 and 24, but memory holds rows there while GDScript's `.x` is a column. The Blood fields are `row_x`, `row_y`, `row_z`.

`godot.Engine` is a bundle of four services: `Core`, the hand-written glue functions, `Interface`, the 179 generated ones, `Builtin`, the glue behind the builtin type functions, and `Classes`, the glue behind engine class calls. Game code writes `needs { godot.Engine }`.

## Typed functions for utility functions and builtin types

`gen/builtin.py` writes one Blood function per utility function, constructor, method, operator, member, constant and index read. `godot/utility.blood` holds the 114 utility functions and `godot/builtin/` holds one file per builtin type, about 21,000 lines in total.

The names follow GDScript where Blood allows it:

| GDScript | Blood |
|---|---|
| `sin(x)` | `godot.sin(x)` |
| `Vector2(1, 2)` | `Vector2.new(1.0, 2.0)` |
| `Vector2(other_vector2i)` | `Vector2.from_vector2i(other)` |
| `v.x`, `v.x = 3` | `v.x()`, `v.set_x(3.0)` |
| `v[0]` | `v.get_index(0)` |
| `v.angle_to(w)` | `v.angle_to(w)` |
| `v * 2`, `v * 2.5`, `v == w` | `v.multiply_int(2)`, `v.multiply_float(2.5)`, `v.equal(w)` |
| `-v` | `v.negate()` |
| `max(a, b)`, `max(a, b, c, d)` | `godot.max(a, b)`, `godot.max_with([arg(a), arg(b), arg(c), arg(d)])` |

An operator's name is the operation, followed by the right-hand type when the same operation exists for several types.

Two traits keep call sites short:

- `Text` is implemented by Blood's `str` and by `GString`, `StringName` and `NodePath`. A parameter that Godot declares as a string takes any of them, so `name.contains("abc")` works without building a `GString` first.
- `Argument` is implemented by every type that can become a `Variant`. A parameter that Godot declares as `Variant` takes any of them. Functions with a variable number of arguments take a slice of `Arg`, built with `arg(value)`.

Godot's own direct operator functions skip checks that GDScript makes first. Calling them raw crashed the engine in two cases: integer division or remainder by zero, and `in` on a null object. Those operators, and every operator with a `Variant` on one side, go through Godot's checked evaluator instead, which is the path GDScript takes and returns the same error value GDScript sees.

Non-constructor ptrcalls (`GDExtensionPtrBuiltInMethod`, `GDExtensionPtrOperatorEvaluator`, and `GDExtensionMethodBindPtrCall`) expect an already-constructed value in `Array` and `Dictionary` return slots rather than zeroed memory. Both `godot/glue/classes.c` and `godot/glue/builtin.c` (via `gen/builtin.py`) default-construct those return slots before calling Godot; constructors receive zeroed uninitialized storage.

Optional arguments work as in GDScript for 110 of the 126 methods that have them: `text.split_floats(",")` leaves `allow_empty` at its default. The other 16 have a default of text or `Variant` type. Blood 0.0.23 rejects a default on a parameter of generic type, so each of those gets a companion ending in `_default` that leaves every optional argument out:

```blood
let letters = words.split_default()
let missing = scores.get_default("missing")
```

To set a later optional argument, call the full function: `words.split("", false)`.

The seven enums on builtin types are generated like class enums. `godot.Vector3.AXIS_Z` has type `godot.Vector3.Axis`, and `.value` gives the number.

## Typed functions for engine classes

`gen/classes.py` writes one file per engine class into the `classes/` package: 1,068 classes, 15,756 methods, about 13.4 MB of Blood. `Object` and its methods live in `godot/` so that registration can use them without the big package.

Ownership follows what the engine does:

| Kind | Examples | In Blood | Who frees it |
|---|---|---|---|
| Ordinary object | `Node`, `Sprite2D` | Copyable handle holding the address | Godot or the scene tree. Call `queue_free()` or `free()` |
| Reference-counted object | `Texture2D`, `Resource` | Linear value that owns one reference | The code that received it, with `defer x.release()` |

The rule for reference-counted values: write `defer x.release()` once when you receive one. Call `retain()` for a second owner. Passing it to a function only lends it. Forgetting the release is a compile error.

```blood
let .Some(root) = parent.cast<godot.Node>() else { return false }
let sprite = godot.Sprite2D.new()
sprite.set_position(godot.Vector2 { x: 1.0, y: 2.0 })
root.add_child(sprite)
let texture = godot.PlaceholderTexture2D.new()
defer texture.release()
sprite.set_texture(texture)
godot.Input.singleton().is_action_pressed("ui_accept")
```

- A downcast is `object.cast<godot.Node>()` and returns an `Option`.
- To hand a reference-counted value to Godot, use `godot.Variant.from(x.as_object())`. The Variant holds its own reference.
- A method called on a null handle reports an error and returns a default value. It does not crash.
- A handle to a freed node is not detected.

Inherited methods are opt-in. Every class has its own methods. Giving every class its parents' methods as well makes 161,128 functions and needs 9.9 GB of memory to build, so only the classes named in `classes/inherited.txt` get them: 17 common ones such as `Node2D`, `Control` and `Sprite2D`. For any other class, step up first: `x.as_node().add_child(child)`.

Build cost of a small game library against the chosen setup, measured on a busy machine: 6 to 9 seconds and 1.2 to 1.3 GB for a first build, under 1 second after an edit to game code.

Three names differ from GDScript because Blood reserves them or they clash: the `Engine` class is `EngineSingleton`, `GDScript.new` is `new_instance`, and a method named `copy` is `copy_`.

Properties use their getter and setter methods. The 439 indexed properties get `get_<name>` and `set_<name>`.

## Generator

`gen/` is Python 3 using only the standard library.

- Input: `api/<version>/extension_api.json` and `gdextension_interface.h`.
- Output: C glue and Blood wrappers under `godot/`, and the conformance runner under `conformance/`.
- The same input always produces byte-identical output.
- Generated files carry no comments and are never edited by hand.

Python was chosen over Blood for the generator because it is quicker to write and change while the design moves. The output is what ships.

## Conformance

The proof has an oracle and a runner.

1. The generator writes a list of cases: a function or method, plus sample arguments.
2. The oracle is a GDScript script. Godot runs it headless and records what each case returns.
3. The runner is a Blood library built on the binding. It makes the same calls and records what Blood gets.
4. Both sides turn results into text with the engine's own `var_to_str`, so equal values give equal text and neither side needs its own formatter.
5. A script compares the two files and writes the coverage table for the README.

Cases that cannot be compared exactly, such as console output and clocks, are listed with a reason in `conformance/exclusions.tsv`. Some of them get a case that only has to run.

Engine class methods get the Resolve level for the 15,756 that can be looked up. The 1,449 virtual methods are called by the engine, never looked up, and are proven at the Use level. The Call level for engine classes covers 12,066 of the 15,756 resolvable methods (and 3,928 of 4,162 settable properties via set-then-read-back); the rest are accounted for with reasons in `conformance/class_exclusions.tsv`.

Files, all tab-separated with a header row:

| File | Columns |
|---|---|
| `cases.tsv` | `id, kind, type, name, index, hash, return_type, argument_types, observe, target`, then one cell per argument |
| `expected.tsv`, `actual.tsv` | `id, status, result`. Status is `ok`, `ran` or `error` |
| `resolve.tsv` | `id, group, type, name, index, hash, right_type` |
| `exclusions.tsv` | `id, reason` |

A case id ends in a number, or in `.default0`, `.default1` and so on for a call that leaves every optional argument out.

Rules the Blood runner copies from the oracle so results match:

- Seed the random generator with `seed(12345)` before every case. This makes the random functions comparable.
- Record what the `observe` cell names: the return value, the target after the call, both, or a derived value such as `target.keys()`.
- Describe a `Callable` or `Signal` as a list of its properties, because `var_to_str` prints them as empty.
- Build the arguments that start with `@` by hand, because `str_to_var` cannot parse them. `oracle.gd` holds the reference for both rules.

The oracle compiles a small GDScript function per case, so the recorded result is real GDScript behaviour.

Engine classes have their own three files, `class_cases.tsv`, `class_expected.tsv` and `class_exclusions.tsv`, with the same columns.

- Kinds are `class_method`, `static_method`, `singleton_method` and `create`. Ids start with `e.` for methods and `n.` for creation.
- `type` is the class that declares the method. `target` is the class to create, `@Name` for a singleton, `Node/Node` for a node with one child named `Child`, `in_tree <Class>` for a node placed inside the scene tree, or `ready <Class>` for a pre-populated fixture built by `conformance/oracle/fixtures.gd`. An abstract class is exercised through its first creatable subclass.
- Arguments may be sample literals from `gen/samples.py`, enum values from the dump, `@new X` (creates an object), or `@child` (the target's child).
- `observe` is `result`, a getter to call afterwards (including property set-then-read-back pairs), or `none` for run-only cases.
- An object result is recorded as its class name, and an RID as whether it is valid, because ids change between runs.
- Each case uses a fresh target, seeds the RNG with 12345 before both target creation and the call, and frees what it made.

Safety and repeatability sit on two layers: `gen/class_safety.py` holds the deny list of 1,450 process, OS, file, network, device, native-loader and editor calls that neither the oracle nor Blood ever invokes, and both `conformance/run_class_oracle.sh` and `conformance/class_runner/run.sh` run Godot inside a `bwrap` sandbox with a read-only filesystem, no network and a temporary home folder. `conformance/oracle/class_probe.gd` probes candidate arguments, setters and fixtures before the oracle locks in `class_cases.tsv`. The oracle runs batches in separate Godot processes, narrows a crash or hang down to one call and excludes it, then repeats shuffled runs with a different locale, timezone, home folder and memory fill until a round excludes nothing; consecutive runs write byte-identical TSV files.

`gen/class_runner.py` inlines case calls and constructors into grouped `match` arms rather than emitting one top-level Blood function per case. That shrinks `conformance/class_runner/calls.blood` from ~13,850 functions to ~135 functions and brings peak build memory down from 3.40 GB to 1.43 GB (and the builtin runner from 3.23 GB to 1.34 GB).

## Threads and crashes

- A Blood trap inside a method does not take Godot down. The glue reads Blood's trap code after every call and reports the trap to Godot with the Blood file and line. The caller receives the return type's default value.
- The object that trapped is unusable afterwards. Traps also skip `defer`, so Godot values that were live at the trap leak.
- An object can only be used on the thread that created it. Use from another thread reports an error.
- Blood's thread enter and leave calls are not needed on the main thread, and a Godot `Thread` ran without them. Whether long-lived worker threads need them is not settled.

## Bench

Three variants share one GDScript driver in `bench/project/`: `gdscript`, `rust_gdext` and `blood_binding`. Each native variant is a class with the same three methods:

| Method | Workload |
|---|---|
| `nearest(ticks: int) -> int` | Pure computation |
| `nodes(parent: Node, count: int, frames: int) -> int` | Many small engine calls. Includes creating the nodes |
| `bulk(count: int, frames: int) -> int` | Bulk data. Hands one `PackedVector2Array` per frame to `Polygon2D.polygon` |

The classes are `BenchRust` and `BenchBlood`. The runner skips a variant whose class is missing. Each method returns a checksum, and a time only counts when every variant agrees on it.

Blood also runs `nearest` and the computing half of `bulk` as a standalone binary, to show the speed with no binding in the way.

## Open questions

1. Do long-lived worker threads need Blood's thread enter and leave calls?

## Decisions made

| Question | Answer |
|---|---|
| Where is the entry symbol? | A Blood export in the game's package |
| How do owning types clean up? | Linear structs with explicit release |
| How are game classes registered? | Explicit calls in one library description block |
| Who holds C function pointers? | The C glue |
| Why did the first editor import abort? | A Godot 4.7.2 bug in its docs step. The glue unregisters its classes early in the editor to avoid it |
| Can several Blood builds run at once in this workspace? | Yes, tested |
| How does call cost grow with many classes? | About 30 ns between 1 and 200 classes, after the event was packed into one argument |
| Are the 1,068 engine classes split into packages? | No. One package, `classes/`, with inherited methods only for listed classes |
| How long do 21,000 generated lines for builtin types take to build? | They build as part of the `godot` package. Splitting was not needed |
| What about results that differ between runs of Godot itself? | Excluded from exact comparison with a reason, and still called. Example: ordering of `StringName` |

## Known limits

- No Android, iOS or web. Blood 0.0.23 has no such targets.
- Single-precision builds only. The dump is from a single-precision engine.
- The 82 editor-only classes are generated but nothing has been run inside the editor.
- Typed signals are not generated.
- Blood files cannot be attached to nodes as scripts. Blood code is a compiled class, not a script resource.
- No hot reload.
