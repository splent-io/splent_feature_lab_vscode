from splent_framework.fixtures.fixtures import *  # noqa: F401,F403

import pytest

TOKEN = "agent-token-for-tests"


@pytest.fixture(autouse=True)
def lab(test_app, monkeypatch):
    """Two machines, the agents' token, tunnels on, and the pages in English
    whatever the product under test serves by default."""
    for key, value in {
        "RESERVATIONS_NODES": "Machine 1,Machine 2",
        "RESERVATIONS_NODE_MEMORY_GB": 110,
        "NODE_MONITOR_TOKEN": TOKEN,
        "LAB_SESSIONS_NODE_ADDRESSES": "10.0.0.11,10.0.0.12",
        "LAB_SESSIONS_MACHINE_GB": "128",
        "LAB_VSCODE_TUNNELS": True,
    }.items():
        monkeypatch.setitem(test_app.config, key, value)
    supported = test_app.config.get("BABEL_SUPPORTED_LOCALES") or ["en"]
    if isinstance(supported, str):
        supported = [code.strip() for code in supported.split(",") if code.strip()]
    if "en" not in supported:
        supported = [*supported, "en"]
    monkeypatch.setitem(test_app.config, "BABEL_SUPPORTED_LOCALES", list(supported))
    monkeypatch.setitem(test_app.config, "BABEL_DEFAULT_LOCALE", "en")
    # What lab_sessions tells the machines about a person's storage is not
    # these tests' business (and lab_storage may not be in the app).
    from splent_io.splent_feature_lab_sessions import services as lab_sessions

    monkeypatch.setattr(lab_sessions, "_storage_account", lambda user: (None, None))


@pytest.fixture
def spanish(test_app, monkeypatch):
    supported = test_app.config.get("BABEL_SUPPORTED_LOCALES") or ["en"]
    if isinstance(supported, str):
        supported = [code.strip() for code in supported.split(",") if code.strip()]
    if "es" not in supported:
        supported = [*supported, "es"]
    monkeypatch.setitem(test_app.config, "BABEL_SUPPORTED_LOCALES", list(supported))
    monkeypatch.setitem(test_app.config, "BABEL_DEFAULT_LOCALE", "es")
