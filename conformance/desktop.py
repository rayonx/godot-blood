import os
import platform
import re
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import compare

ROOT = Path(__file__).resolve().parent


def stage(name, work, library):
    source = ROOT / name
    project = work / 'project'
    data = work / 'data'
    (data / 'home').mkdir(parents=True)
    (data / 'tmp').mkdir()
    (project / 'bin').mkdir(parents=True)
    (project / '.godot').mkdir()
    generators = ['glue', 'values', 'builtin', 'runner'] if name == 'runner' else ['classes', 'class_runner']
    for generator in generators:
        subprocess.run([sys.executable, '-B', ROOT.parent / 'gen' / f'{generator}.py'], check=True)
    subprocess.run(['blood', 'build', name, '--emit', 'cdylib', '-o', project / 'bin' / library],
                   cwd=source, check=True, env=dict(os.environ, BLOOD_JOBS='3'))
    for path in (source / 'project').iterdir():
        if path.suffix in {'.gd', '.gdextension', '.godot'} and path.is_file():
            shutil.copyfile(path, project / path.name)
    for script in ['oracle'] if name == 'runner' else ['oracle', 'fixtures', 'class_oracle']:
        shutil.copyfile(ROOT / 'oracle' / f'{script}.gd', project / f'{script}.gd')
    tables = ['samples', 'case_functions', 'writes'] if name == 'runner' else ['calls']
    inputs = ['cases', 'resolve'] if name == 'runner' else ['class_cases']
    for table in tables + inputs:
        path = (ROOT if table in inputs else source / 'project') / f'{table}.tsv'
        (project / path.name).write_text(path.read_text(encoding='utf-8'), encoding='utf-8', newline='\n')
    (project / '.godot/extension_list.cfg').write_text(f'res://{name}.gdextension\n', encoding='utf-8', newline='\n')


def run(prefix, work, script, *args, marker=None):
    data = work / 'data'
    env = {key: os.environ[key] for key in ('PATH', 'USER', 'SystemRoot') if key in os.environ}
    env.update(HOME=str(data / 'home'), TMPDIR=str(data / 'tmp'), LANG='C.UTF-8', LC_ALL='C.UTF-8', TZ='UTC')
    if os.name == 'nt':
        env.update(USERPROFILE=env['HOME'], APPDATA=env['HOME'], LOCALAPPDATA=env['HOME'],
                   TMP=env['TMPDIR'], TEMP=env['TMPDIR'])
    cmd = [*prefix, '--headless', '--path', work / 'project']
    if marker:
        cmd.append('--verbose')
    print(f'== {script}', flush=True)
    result = subprocess.run([*cmd, '--script', f'res://{script}.gd', '--', *args], cwd=data, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300,
                            encoding='utf-8', errors='replace')
    output = result.stdout
    if result.returncode or (marker and f'{marker} PASS' not in output.splitlines()):
        print(output[-5000:])
        raise SystemExit(f'{script} failed (exit {result.returncode}, expected {marker or "clean exit"})')
    if marker:
        print(f'{marker} PASS')
    return output


def verify(cases, expected, actual, reference):
    ids = set(compare.read_ids(cases))
    if ids != expected.keys() or ids != reference.keys():
        raise SystemExit(f'{cases.name}: oracle and reference must cover the same case IDs')
    changed = [key for key, row in expected.items() if reference[key] != row]
    print(f'{len(changed)} native Godot differences from Linux:', ', '.join(changed[:30]))
    for key in changed:
        if expected[key][0] != reference[key][0]:
            raise SystemExit(f'{key}: oracle status changed')
    _, problems = compare.compare_calls(expected, actual)
    print(f'{len(ids)} cases, {len(problems)} problems')
    if problems:
        raise SystemExit('\n'.join(line[:350] for line in problems[:30]))


def builtins(prefix, work):
    project = work / 'project'
    data = work / 'data'
    cases = project / 'cases.tsv'
    types = {line.split('\t')[0] for line in (project / 'samples.tsv').read_text(encoding='utf-8').splitlines()[1:]}
    types.add('Object')
    for script, marker, args in [
        ('resolve', 'RESOLVE', [project / 'resolve.tsv', data / 'resolved.tsv']),
        ('round_trip', 'ROUND TRIP', ['none']),
        ('oracle', None, [cases, data / 'expected.tsv']),
        ('call', 'CALL', [cases, data / 'actual.tsv']),
        ('extra', 'EXTRA', [cases]),
        ('leaks', 'LEAKS', [cases]),
    ]:
        output = run(prefix, work, script, *args, marker=marker)
        for line in output.splitlines():
            orphan = re.match(r'^Orphan StringName: (\S+) ', line)
            if orphan and orphan[1] in types:
                continue
            if re.search(r'leaked|crash|\borphan\b', line, re.I):
                raise SystemExit(f'{script}: {line}')
    resolved = compare.read_table(data / 'resolved.tsv', 2)
    wanted = compare.read_table(ROOT / 'resolve.tsv', 7)
    _, problems = compare.compare_resolve(wanted, resolved)
    if problems:
        raise SystemExit('\n'.join(problems[:30]))
    print(f'{len(wanted)} lookups resolved')
    verify(cases, compare.read_table(data / 'expected.tsv', 3), compare.read_table(data / 'actual.tsv', 3),
           compare.read_table(ROOT / 'expected.tsv', 3))


def leaks(output):
    return sorted(re.findall(r'[0-9]+ (?:ObjectDB instances|RID allocations of type .*) (?:were|was) leaked', output))


def classes(prefix, work):
    cases = work / 'project/class_cases.tsv'
    data = work / 'data'
    checks = run(prefix, work, 'checks', 'unused', 'unused', marker='CLASS CHECKS')
    if re.search('Leaked instance|leaked', checks):
        raise SystemExit(checks[-3000:])
    oracle = run(prefix, work, 'class_oracle', cases, data / 'expected.tsv', '0')
    output = run(prefix, work, 'run_cases', cases, data / 'actual.tsv')
    if leaks(oracle) != leaks(output):
        raise SystemExit(f'Leaks differ: Godot {leaks(oracle)}, Blood {leaks(output)}')
    expected = compare.read_table(data / 'expected.tsv', 3, header=False)
    actual = compare.read_table(data / 'actual.tsv', 3, header=False)
    pid = re.search(r'^Godot process: ([1-9][0-9]*)$', output, re.M)
    if not pid:
        raise SystemExit('Missing Godot process ID')
    expected['e.OS.get_process_id.0'] = ['ok', pid[1]]
    verify(cases, expected, actual, compare.read_table(ROOT / 'class_expected.tsv', 3))


@contextmanager
def linux_command(editor, work):
    data = work / 'data'
    yield [
        'bwrap', '--ro-bind', '/', '/', '--dev', '/dev', '--proc', '/proc', '--tmpfs', '/tmp',
        '--ro-bind', work, work, '--bind', data, data, '--chdir', data,
        '--unshare-net', '--unshare-pid', '--die-with-parent', 'prlimit', '--core=1:1', editor,
    ]


def main():
    host = platform.system(), platform.machine().lower()
    if host == ('Linux', 'x86_64'):
        command = linux_command
        library = 'lib{}.so'
    elif host == ('Darwin', 'arm64'):
        from macos_box import command
        library = 'lib{}.dylib'
    elif host == ('Windows', 'amd64'):
        from windows_box import command
        library = '{}.dll'
    else:
        raise SystemExit(f'Unsupported host: {host}')
    executable = shutil.which(os.getenv('GODOT', 'godot'))
    if not executable:
        raise SystemExit('Set GODOT to the Godot executable')
    editor = Path(executable).resolve()
    for name, check in [('runner', builtins), ('class_runner', classes)]:
        with TemporaryDirectory() as folder:
            work = Path(folder).resolve()
            stage(name, work, library.format(name))
            with command(editor, work) as prefix:
                check(prefix, work)
    print('CONFORMANCE PASS')


if __name__ == '__main__':
    main()
