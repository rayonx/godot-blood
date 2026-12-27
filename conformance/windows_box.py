import os
import shutil
import subprocess
import uuid
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def command(editor, work):
    if editor.name.lower().endswith("_console.exe"):
        editor = editor.with_name(editor.name[:-len("_console.exe")] + ".exe")
    godot = work / "godot.exe"
    shutil.copyfile(editor, godot)

    data = work / "data"
    tmp = str(data / "tmp")
    launcher = work / "windows_box.exe"
    subprocess.run(
        ["clang-cl", "/nologo", "/MT", f"/Fe{launcher.name}", Path(__file__).resolve().with_suffix(".c"),
         "/link", "/subsystem:windows", "userenv.lib", "advapi32.lib"],
        cwd=work, env=dict(os.environ, TEMP=tmp, TMP=tmp), check=True,
    )

    name = "GodotBlood." + uuid.uuid4().hex
    sid = subprocess.check_output([launcher, name], cwd=work, text=True).strip()
    icacls = Path(os.environ["SystemRoot"]) / "System32" / "icacls.exe"
    for directory, option, value in (
        (work, "/grant", f"*{sid}:(OI)(CI)RX"),
        (data, "/grant", f"*{sid}:(OI)(CI)M"),
        (data, "/setintegritylevel", "(OI)(CI)L"),
    ):
        subprocess.run([icacls, directory, option, value], check=True, stdout=subprocess.DEVNULL)

    yield [str(launcher), name, str(godot)]
