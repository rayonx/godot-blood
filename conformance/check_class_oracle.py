import subprocess
import sys
import tempfile
from pathlib import Path

import class_oracle


def row(key, owner, name, target, *arguments, observe="result", returned="void"):
    return [key, "class_method", owner, name, "", "", returned, "", observe, target, *arguments]


def main():
    class_oracle.TIMEOUT = 6
    class_oracle.SINGLE_TIMEOUT = 4
    safe = [row(f"safe{i}", "Node", "get_name", "Node", returned="StringName") for i in range(6)]
    bad = {
        "crash": row("crash", "OS", "crash", "@OS", '"on purpose"', observe="OS.get_name"),
        "hang": row("hang", "OS", "delay_msec", "@OS", "600000", observe="OS.get_name"),
        "late": ["late", "create", "Object", "get_class", "", "", "String", "", "result", "PhysicsServer2DExtension"],
    }
    with tempfile.TemporaryDirectory() as folder:
        run = class_oracle.Pass(Path(folder), "check", 0, "C.UTF-8", "UTC", subprocess.DEVNULL)
        results, excluded = run.solve([*safe[:2], bad["crash"], *safe[2:4], bad["hang"], safe[4], bad["late"], safe[5]])
    rows = [[key] for key in ("same", "differs", "broken")]
    first = {"same": ("ok", "1"), "differs": ("ok", "1"), "broken": ("ok", "1")}
    second = {"same": ("ok", "1"), "differs": ("ok", "2"), "broken": ("error", "reason")}
    judged = class_oracle.judge(rows, first, (second, {}))
    checks = {
        "safe cases survive": set(results) == {case[0] for case in safe},
        "only the culprits are excluded": set(excluded) == set(bad),
        "crash is named": excluded.get("crash", "").startswith("crashes the engine"),
        "hang is named": excluded.get("hang", "").startswith("hangs"),
        "delayed crash is traced": excluded.get("late", "").startswith("makes a later call fail"),
        "unstable and broken cases are dropped": judged == {"differs": class_oracle.VARIES, "broken": "reason"},
    }
    for name, passed in checks.items():
        print(f"{'pass' if passed else 'FAIL'}: {name}")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
