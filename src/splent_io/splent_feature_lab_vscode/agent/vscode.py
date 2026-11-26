"""vscode: VS Code's tunnel in a lab session, a helper of lab_sessions' agent.

Installed on each machine beside the agent, as root's and written by nobody
else (see README.md in this folder):

    install -D -m 644 vscode.py /opt/spark-sessions/helpers/vscode.py

The agent runs what this module gives in the lab, as the session's owner,
when the portal asks for the helper "vscode" (its owner pressed «Open in VS
Code»): VS Code's command line, downloaded into the lab the first time,
runs ``code tunnel``; its owner signs in with GitHub (the agent reads the
code they give GitHub in what it says) and then their desktop VS Code
reaches the lab through Microsoft's tunnel service. Everything it keeps
(the sign-in, the server, its extensions) is under VSCODE_DIR, outside the
home: it is not kept with the session and goes with the lab. Stopping it
also takes it off its owner's account.

Standard library only, like the agent.
"""

import re

#: Where the command line, the sign-in, the server and its extensions go.
VSCODE_DIR = "/tmp/vscode"
VSCODE_CLI = (
    "https://code.visualstudio.com/sha/download?build=stable&os=cli-alpine-{arch}"
)
#: The tunnel's own process, found without finding the shell that looks.
PROCESS = "[/]tmp/vscode/code tunnel --accept-server-license-terms"
DEVICE = re.compile(
    r"log into (https://github\.com/login/device)\S* and use code"
    r" ([A-Z0-9]{4}-[A-Z0-9]{4})"
)
LINK = re.compile(r"https://vscode\.dev/tunnel/[\w./%~-]+")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
#: The agent's mark of a helper that runs, after what it said.
RUNNING_MARK = "__running__"

ENV = ("-e", f"VSCODE_CLI_DATA_DIR={VSCODE_DIR}/cli")
LOOK = (
    f"tail -c 20000 {VSCODE_DIR}/tunnel.log 2>/dev/null; echo; "
    f'pgrep -f "{PROCESS}" >/dev/null && echo {RUNNING_MARK}'
)
#: Stops it and takes it off its owner's account; nothing to do when the
#: command line was never downloaded.
STOP = (
    f"[ -x {VSCODE_DIR}/code ] || exit 0; "
    f"{VSCODE_DIR}/code tunnel kill >/dev/null 2>&1; "
    f'pkill -f "{PROCESS}"; '
    f"{VSCODE_DIR}/code tunnel unregister >/dev/null 2>&1; "
    f"rm -f {VSCODE_DIR}/tunnel.log; true"
)


def tunnel_name(sid):
    """The name the tunnel of session ``sid`` takes in its owner's VS Code
    (the portal's tunnel_name says the same)."""
    return f"session-{int(sid)}"


def start(sid):
    """The shell line that runs the tunnel in lab ``sid``: everything it
    says goes to tunnel.log, which LOOK reads."""
    d = VSCODE_DIR
    return (
        f"mkdir -p {d} && exec > {d}/tunnel.log 2>&1; "
        'case "$(uname -m)" in aarch64|arm64) a=arm64;; x86_64|amd64) a=x64;; '
        '*) echo "error: VS Code has no build for $(uname -m)"; exit 1;; esac; '
        f'[ -x {d}/code ] || curl -sSfL "{VSCODE_CLI.format(arch="$a")}"'
        f" | tar -xz -C {d}"
        ' || { echo "error: VS Code could not be downloaded"; exit 1; }; '
        f"exec {d}/code tunnel --accept-server-license-terms"
        f" --name {tunnel_name(sid)}"
        f" --server-data-dir {d}/server --extensions-dir {d}/extensions"
    )


def state(said, running):
    """(state, detail) of the tunnel, from what it said and whether it runs:
    "ready" with the link that opens it, "login" with the code its owner
    gives GitHub, "starting", or "failed" with its last words."""
    text = ANSI.sub("", said or "")
    links = LINK.findall(text)
    if running and links:
        return "ready", links[-1]
    if running:
        found = DEVICE.findall(text)
        return ("login", found[-1][1]) if found else ("starting", "")
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("*")
    ]
    return "failed", (lines[-1][:200] if lines else "VS Code stopped")
