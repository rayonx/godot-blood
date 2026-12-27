from contextlib import contextmanager


PROFILE = """
(version 1)
(deny default)
(allow sysctl-read)
(allow file-read-metadata)
(allow mach-lookup
    (global-name "com.apple.SecurityServer")
    (global-name "com.apple.trustd.agent"))
(allow file-read*
    (literal "/" "/dev/random" "/dev/urandom")
    (subpath "/private/etc" "/usr/share"))
(allow file-read* file-map-executable
    (subpath "/System" "/usr/lib" (param "PROJECT"))
    (literal (param "EDITOR")))
(allow file-read* file-write* (subpath (param "DATA")))
(allow process-exec (literal (param "EDITOR")))
"""


@contextmanager
def command(editor, work):
    editor = editor.resolve(strict=True)
    yield [
        "/usr/bin/sandbox-exec",
        "-D", f"EDITOR={editor}",
        "-D", f"PROJECT={work / 'project'}",
        "-D", f"DATA={work / 'data'}",
        "-p", PROFILE,
        str(editor),
    ]
