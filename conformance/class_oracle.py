import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "gen"))

import api as model
import class_cases
from cases import CASE_COLUMNS, write_table

GODOT = os.environ.get("GODOT", str(Path.home() / ".local/opt/godot/Godot_v4.7.2-stable_linux.x86_64"))
PROCESSES = 7
TIMEOUT = 90
SINGLE_TIMEOUT = 15
SURVEY_TIMEOUT = 12
SURVEY_SIZE = 80
MEMORY_LIMIT = 3 << 30
UNREPEATED_LIMIT = 3
BATCH_SIZE = 250
ROUND_LIMIT = 10
SHUFFLES = 4
SHUFFLE_SIZE = 3000
VARIES = "varies between runs"
CRASHES_LATER = "crashes the engine only after other calls"
WAVE = 4


class Pass:
    def __init__(self, work, name, wait_seconds, language, timezone, stdout, junk_byte=0):
        self.work = work / name
        self.project = self.work / "project"
        self.home = self.work / "home"
        self.home.mkdir(parents=True)
        (self.work / "tmp").mkdir()
        shutil.copytree(ROOT / "oracle", self.project, ignore=shutil.ignore_patterns(".godot"))
        settings = self.project / "project.godot"
        settings.write_text(settings.read_text(encoding="utf-8").replace("oracle", f"oracle {name}"), encoding="utf-8")
        self.wait_seconds = wait_seconds
        self.stdout = stdout
        kept = {key: os.environ[key] for key in ("PATH", "USER") if key in os.environ}
        self.environment = {**kept, "HOME": str(self.home), "LANG": language, "LC_ALL": language, "LANGUAGE": language, "TZ": timezone, "TMPDIR": str(self.work / "tmp")}
        if junk_byte:
            self.environment["GLIBC_TUNABLES"] = f"glibc.malloc.perturb={junk_byte}:glibc.malloc.tcache_count=0"

    def command(self, folder, script, seconds):
        box = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--bind", str(self.work), str(self.work)]
        box += ["--unshare-net", "--unshare-pid", "--die-with-parent", "--chdir", str(folder)]
        limits = ["prlimit", "--core=1:1", f"--data={MEMORY_LIMIT}", "timeout", "--kill-after=5", str(seconds)]
        godot = [GODOT, "--headless", "--path", str(self.project), "--script", script]
        return [*box, *limits, *godot, "--", str(folder / "cases.tsv"), str(folder / "expected.tsv"), str(self.wait_seconds)]

    def attempt(self, rows, script="class_oracle.gd", reads=(), limit=TIMEOUT):
        with tempfile.TemporaryDirectory(dir=self.work) as folder:
            folder = Path(folder)
            write_table(folder / "cases.tsv", CASE_COLUMNS, rows)
            (folder / "reads.tsv").write_text("".join(f"{owner}\t{name}\n" for owner, name in reads), encoding="utf-8")
            seconds = min(limit, SINGLE_TIMEOUT if len(rows) == 1 else TIMEOUT)
            with open(folder / "stderr", "w") as errors:
                command = self.command(folder, script, seconds)
                code = subprocess.run(command, env=self.environment, stdin=subprocess.DEVNULL, stdout=self.stdout or errors, stderr=errors).returncode
            failure = f"hangs for more than {seconds} seconds" if code in (124, 137) else None
            log = (folder / "stderr").read_text(encoding="utf-8", errors="replace")
            if failure is None and code:
                signal = re.search(r"crashed with signal (\d+)", log)
                if not signal and 0 < code <= 128:
                    sys.exit(f"godot exited with {code}:\n{log[-2000:]}")
                failure = f"crashes the engine with signal {signal[1] if signal else abs(code) % 128}"
            output = folder / "expected.tsv"
            text = output.read_text(encoding="utf-8") if output.exists() else ""
            lines = [line.split("\t") for line in text.split("\n")[:-1]]
            if [line[0] for line in lines] != [row[0] for row in rows[:len(lines)]] or (not failure and len(lines) != len(rows)):
                sys.exit(f"the oracle did not answer the cases it was given, from {rows[0][0]}:\n{log[-2000:]}")
            return {line[0]: (line[1], line[2]) for line in lines}, failure

    def narrow(self, rows):
        _, failure = self.attempt(rows[-1:])
        if failure:
            return rows[-1], failure
        _, failure = self.attempt(rows)
        if not failure:
            return None, None
        low, high = 0, len(rows) - 1
        while high - low > 1:
            middle = (low + high) // 2
            _, later = self.attempt(rows[middle:])
            if later:
                low, failure = middle, later
            else:
                high = middle
        return rows[low], f"makes a later call fail: {failure}"

    def solve(self, rows):
        excluded = {}
        unrepeated = 0
        while rows:
            results, failure = self.attempt(rows)
            if not failure:
                return results, excluded
            culprit, reason = self.narrow(rows[:len(results) + 1])
            if culprit is None:
                unrepeated += 1
                if unrepeated > UNREPEATED_LIMIT:
                    sys.exit(f"batch from {rows[0][0]} keeps failing without a repeatable cause: {failure}")
                continue
            print(f"{culprit[0]}: {reason}", flush=True)
            excluded[culprit[0]] = reason
            rows = [row for row in rows if row is not culprit]
        return {}, excluded

    def survey(self, rows, reads):
        answers = {}
        while rows:
            results, failure = self.attempt(rows, "class_probe.gd", reads, SURVEY_TIMEOUT)
            answers.update({key: (status, *text.rpartition("\\n")[::2]) if status == "ok" else (status, text, "") for key, (status, text) in results.items()})
            rows = rows[len(results):]
            if failure and rows:
                _, failure = self.attempt(rows[:1], "class_probe.gd", reads, SURVEY_TIMEOUT)
                answers[rows[0][0]] = ("error", failure or CRASHES_LATER, "")
                rows = rows[1:]
        return answers


def collect(futures):
    results, excluded = {}, {}
    for future in futures:
        batch_results, batch_excluded = future.result()
        results.update(batch_results)
        excluded.update(batch_excluded)
    return results, excluded


def survivors(rows, outcome):
    results, excluded = outcome
    failed = {key: result[1] for key, result in results.items() if result[0] == "error"}
    return [row for row in rows if results.get(row[0], ("error",))[0] != "error"], {**excluded, **failed}


def judge(rows, first, later):
    stable, excluded = survivors(rows, later)
    changed = {row[0] for row in stable if first[row[0]] != later[0][row[0]]}
    return {**excluded, **dict.fromkeys(changed, VARIES)}


def split(rows, size):
    return [rows[start:start + size] for start in range(0, len(rows), size)]


def run_all(pool, work):
    return collect([pool.submit(run.solve, rows) for run, rows in work])


def settle(pool, batched, shuffled, rows, label):
    first = run_all(pool, [(batched, batch) for batch in split(rows, BATCH_SIZE)])
    kept, excluded = survivors(rows, first)
    scrambled = run_all(pool, [(shuffled[place % len(shuffled)], batch) for place, batch in enumerate(split(kept, BATCH_SIZE))])
    unstable = judge(kept, first[0], scrambled)
    print(f"{label}: {len(rows)} calls run twice, {len(excluded) + len(unstable)} excluded", flush=True)
    for number in range(1, ROUND_LIMIT + 1):
        excluded.update(unstable)
        kept = [row for row in kept if row[0] not in unstable]
        orders = [random.Random(f"{number} {place}").sample(kept, len(kept)) for place in range(len(shuffled))]
        futures = [[pool.submit(run.solve, part) for part in split(order, SHUFFLE_SIZE)] for run, order in zip(shuffled, orders)]
        unstable = {}
        for parts in futures:
            unstable.update(judge(kept, first[0], collect(parts)))
        print(f"{label}: shuffled round {number}: {len(kept)} calls run {len(shuffled)} times, {len(unstable)} excluded", flush=True)
        if not unstable:
            return kept, {row[0]: first[0][row[0]] for row in kept}, excluded
    sys.exit(f"results still change after {ROUND_LIMIT} rounds")


def explore(pool, batched, classes, goals, reads):
    waiting = {goal: class_cases.attempts(classes, goal, number) for number, goal in enumerate(goals)}
    tried = {goal: [] for goal in goals}
    while waiting:
        rows = [row for left in waiting.values() for row in left[:WAVE]]
        futures = [pool.submit(batched.survey, batch, reads) for batch in split(rows, SURVEY_SIZE)]
        answers = {key: answer for future in futures for key, answer in future.result().items()}
        for goal, left in list(waiting.items()):
            tried[goal] += [(row, answers[row[0]]) for row in left[:WAVE]]
            waiting[goal] = left[WAVE:]
            if not waiting[goal] or class_cases.is_solved(goal, tried[goal]):
                del waiting[goal]
        print(f"explore: {len(rows)} attempts, {len(waiting)} goals left", flush=True)
    return tried


def main():
    api = model.load()
    classes = class_cases.Classes(api)
    rows, excluded, numbers = class_cases.build(api)
    if len({row[0] for row in rows}) != len(rows):
        sys.exit("duplicate ids in the class cases")
    with tempfile.TemporaryDirectory() as folder:
        batched = Pass(Path(folder), "first", 0, "C.UTF-8", "UTC", None)
        shuffled = [
            Pass(Path(folder), f"shuffled {seed}", 1.5, "de_DE.UTF-8", "Asia/Tokyo", subprocess.DEVNULL, 50 * seed)
            for seed in range(1, SHUFFLES + 1)
        ]
        with ThreadPoolExecutor(PROCESSES) as pool:
            kept, _, failed = settle(pool, batched, shuffled, rows, "plain reads")
            excluded.update(failed)
            called = {(row[2], row[3]) for row in kept}
            goals, denied = class_cases.find_goals(classes, called)
            tried = explore(pool, batched, classes, goals, class_cases.snapshot_reads(kept))
            added = class_cases.number_cases(classes, tried, numbers)
            kept, expected, failed = settle(pool, batched, shuffled, kept + added, "all cases")
    excluded = class_cases.explain(classes, kept, excluded, failed, denied, tried, numbers)
    write_table(ROOT / "class_cases.tsv", CASE_COLUMNS, kept)
    lines = ["id\tstatus\tresult"] + ["\t".join([key, *result]) for key, result in expected.items()]
    (ROOT / "class_expected.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    write_table(ROOT / "class_exclusions.tsv", ["id", "reason"], sorted(excluded.items()))
    print(f"class oracle: {len(expected)} cases kept, {len(excluded)} exclusions")
    for reason, count in Counter(reason.split(": ")[0] for reason in excluded.values()).most_common():
        print(f"excluded {count}: {reason}")
    for line in class_cases.summary(classes, kept):
        print(line)


if __name__ == "__main__":
    main()
