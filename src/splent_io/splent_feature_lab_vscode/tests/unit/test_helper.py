"""The machines' part: what the agent runs in a lab, and what it reads in
what the tunnel says. No docker, no network."""

import importlib.util
from pathlib import Path

import pytest

HELPER = Path(__file__).resolve().parents[2] / "agent" / "vscode.py"

BANNER = (
    "*\n* Visual Studio Code Server\n*\n* By using the software, you agree to\n*\n"
    "[2026-11-26 07:40:46] info Using GitHub for authentication, run `code tunnel"
    " user login --provider <provider>` option to change this.\n"
)
DEVICE = (
    "To grant access to the server, please log into"
    " https://github.com/login/device and use code AB12-CD34\n"
)
LINK = "Open this link in your browser https://vscode.dev/tunnel/session-7/home/ana\n"


@pytest.fixture(scope="module")
def vscode():
    spec = importlib.util.spec_from_file_location("vscode_helper", HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_it_gives_what_the_agent_needs(vscode):
    assert callable(vscode.start) and callable(vscode.state)
    assert isinstance(vscode.LOOK, str) and isinstance(vscode.STOP, str)
    assert vscode.ENV == ("-e", "VSCODE_CLI_DATA_DIR=/tmp/vscode/cli")
    assert vscode.LOOK.endswith(f"echo {vscode.RUNNING_MARK}")


def test_what_the_tunnel_says_is_read(vscode):
    assert vscode.state("", True) == ("starting", "")
    assert vscode.state(BANNER, True) == ("starting", "")
    assert vscode.state(BANNER + DEVICE, True) == ("login", "AB12-CD34")
    assert vscode.state(BANNER + DEVICE + LINK, True) == (
        "ready",
        "https://vscode.dev/tunnel/session-7/home/ana",
    )
    failed = BANNER + DEVICE + "[2026-11-26] error Timed out waiting for login\n"
    assert vscode.state(failed, False) == (
        "failed",
        "[2026-11-26] error Timed out waiting for login",
    )
    assert vscode.state("", False) == ("failed", "VS Code stopped")
    assert vscode.state("\x1b[1mTo grant access" + DEVICE[15:], True)[0] == "login"


def test_the_tunnel_keeps_nothing_in_the_home(vscode):
    line = vscode.start(7)
    assert "--name session-7" in line and "--accept-server-license-terms" in line
    assert "cli-alpine-$a" in line and "aarch64|arm64) a=arm64" in line
    assert "/tmp/vscode/server" in line and "/tmp/vscode/extensions" in line
    assert "$HOME" not in line and "/home" not in line


def test_stopping_takes_it_off_the_account_and_is_harmless_without_it(vscode):
    assert "tunnel kill" in vscode.STOP and "tunnel unregister" in vscode.STOP
    assert vscode.STOP.startswith("[ -x /tmp/vscode/code ] || exit 0;")


def test_the_portal_and_the_machine_name_the_tunnel_alike(vscode):
    from splent_io.splent_feature_lab_vscode.services import tunnel_name

    assert tunnel_name(7) == vscode.tunnel_name(7) == "session-7"
