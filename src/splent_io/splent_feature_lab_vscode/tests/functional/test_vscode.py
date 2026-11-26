"""A session opened in desktop VS Code: the owner asks on the session page,
the machine's agent is told and says how it goes, and the page shows it."""

from datetime import datetime, timedelta, timezone

import pytest

from splent_framework.db import db
from splent_framework.helpers.test_helpers_auth import login
from splent_io.splent_feature_auth.models import User
from splent_io.splent_feature_reservations.models import CONFIRMED, Reservation

TOKEN = "agent-token-for-tests"


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def _user(client, email):
    with client.application.app_context():
        user = User(email=email, active=True, role="user")
        user.set_password("test1234")
        db.session.add(user)
        db.session.commit()
        return user.id


def _booking(client, user_id):
    with client.application.app_context():
        start = _now() - timedelta(hours=1)
        r = Reservation(
            user_id=user_id,
            model="PyTorch",
            memory_gb=40,
            mode="code",
            nodes="1",
            start=start,
            end=start + timedelta(hours=3),
            status=CONFIRMED,
        )
        db.session.add(r)
        db.session.commit()
        return r.id


def _agent(client, sessions=None, node=1):
    headers = {"Authorization": f"Bearer {TOKEN}"}
    if sessions is None:
        return client.get(f"/sessions/api/node/{node}", headers=headers)
    return client.post(
        f"/sessions/api/node/{node}", json={"sessions": sessions}, headers=headers
    )


def _asked(client):
    """What the agent of machine 1 is told to run, by session."""
    return {
        s["id"]: s["helpers"].get("vscode")
        for s in _agent(client).get_json()["sessions"]
    }


def _tell(client, rid, state, detail="", ask=None):
    said = {"vscode": {"state": state, "detail": detail, "for": ask}}
    return _agent(
        client, [{"id": rid, "model": None, "console": "ready", "helpers": said}]
    )


def _ready(client, rid):
    return _agent(client, [{"id": rid, "model": None, "console": "ready"}])


def _state(client, rid):
    return client.get(f"/sessions/{rid}/state").get_json()["helpers"]["vscode"]


@pytest.fixture
def ana_on(test_client):
    rid = _booking(test_client, _user(test_client, "ana@example.org"))
    _ready(test_client, rid)
    login(test_client, "ana@example.org", "test1234")
    return rid


def test_a_session_opens_in_desktop_vs_code(test_client, ana_on):
    rid = ana_on
    html = test_client.get(f"/sessions/{rid}").get_data(as_text=True)
    assert "Open in VS Code" in html and f'action="/sessions/{rid}/vscode"' in html
    assert _asked(test_client) == {rid: None}
    assert _state(test_client, rid) == {"state": "off", "detail": ""}

    out = test_client.post(f"/sessions/{rid}/vscode")
    assert out.status_code == 302 and out.headers["Location"].endswith(
        f"/sessions/{rid}#vscode"
    )
    ask = _asked(test_client)[rid]
    assert isinstance(ask, int)
    assert _state(test_client, rid)["state"] == "starting"

    _tell(test_client, rid, "login", "AB12-CD34", ask)
    assert _state(test_client, rid) == {"state": "login", "detail": "AB12-CD34"}
    link = f"https://vscode.dev/tunnel/session-{rid}/home/ana"
    _tell(test_client, rid, "ready", link, ask)
    assert _state(test_client, rid) == {"state": "ready", "detail": link}
    html = test_client.get(f"/sessions/{rid}").get_data(as_text=True)
    assert f'href="{link}"' in html and f"session-{rid}" in html

    # What the agent says of an earlier ask, or of no ask, is not taken.
    _tell(test_client, rid, "failed", "old news", ask - 60)
    assert _state(test_client, rid)["state"] == "ready"
    # Nor a link or a code that is not one.
    _tell(test_client, rid, "ready", "https://example.org/x", ask)
    assert _state(test_client, rid)["detail"] == ""
    _tell(test_client, rid, "login", "<script>", ask)
    assert _state(test_client, rid)["detail"] == ""

    test_client.post(f"/sessions/{rid}/vscode", data={"close": "1"})
    assert _asked(test_client) == {rid: None}
    _tell(test_client, rid, "ready", link, ask)
    assert _state(test_client, rid)["state"] == "off"


def test_asking_again_starts_it_anew(test_client, ana_on):
    rid = ana_on
    test_client.post(f"/sessions/{rid}/vscode")
    first = _asked(test_client)[rid]
    _tell(test_client, rid, "failed", "error Timed out waiting for login", first)
    assert _state(test_client, rid) == {
        "state": "failed",
        "detail": "error Timed out waiting for login",
    }
    # Some minutes later, its owner asks again: a new ask, and nothing of
    # what the agent said of the old one.
    with test_client.application.app_context():
        from splent_io.splent_feature_lab_vscode.models import LabTunnel

        row = db.session.get(LabTunnel, rid)
        row.asked_at -= timedelta(minutes=5)
        db.session.commit()
    assert _asked(test_client)[rid] == first - 300
    test_client.post(f"/sessions/{rid}/vscode")
    again = _asked(test_client)[rid]
    assert again >= first
    assert _state(test_client, rid) == {"state": "starting", "detail": ""}


def test_turning_tunnels_off_closes_them(test_client, test_app, ana_on, monkeypatch):
    rid = ana_on
    test_client.post(f"/sessions/{rid}/vscode")
    assert _asked(test_client)[rid] is not None
    monkeypatch.setitem(test_app.config, "LAB_VSCODE_TUNNELS", False)
    assert _asked(test_client) == {rid: None}
    assert _state(test_client, rid)["state"] == "off"
    html = test_client.get(f"/sessions/{rid}").get_data(as_text=True)
    assert "Open in VS Code" not in html
    # The steps for the Jupyter extension stay.
    assert "Existing Jupyter Server" in html
    # Closing is always possible; opening is not.
    assert test_client.post(f"/sessions/{rid}/vscode").status_code == 404
    assert (
        test_client.post(f"/sessions/{rid}/vscode", data={"close": "1"}).status_code
        == 302
    )


def test_nobody_opens_someone_elses_session(test_client):
    rid = _booking(test_client, _user(test_client, "ana@example.org"))
    _user(test_client, "bea@example.org")
    login(test_client, "bea@example.org", "test1234")
    assert test_client.post(f"/sessions/{rid}/vscode").status_code == 404
    assert _asked(test_client) == {rid: None}


def test_a_session_that_is_over_is_not_opened(test_client):
    rid = _booking(test_client, _user(test_client, "ana@example.org"))
    with test_client.application.app_context():
        r = db.session.get(Reservation, rid)
        r.end = _now() - timedelta(minutes=1)
        db.session.commit()
    login(test_client, "ana@example.org", "test1234")
    assert test_client.post(f"/sessions/{rid}/vscode").status_code == 409


def test_the_card_takes_the_place_of_the_generic_words(test_client, ana_on):
    html = test_client.get(f"/sessions/{ana_on}").get_data(as_text=True)
    assert 'id="vscode"' in html and "Install the <b>Jupyter</b> extension" in html
    assert "A Jupyter client on your computer" not in html
    # Its address is lab_sessions': one, below the steps.
    assert html.count("<code data-ls-copy-text>") == 1
    assert html.index("Install the <b>Jupyter</b>") < html.index(
        "<code data-ls-copy-text>"
    )


def test_the_card_reads_in_spanish(test_client, ana_on, spanish):
    rid = ana_on
    test_client.post(f"/sessions/{rid}/vscode")
    _tell(test_client, rid, "login", "AB12-CD34", _asked(test_client)[rid])
    html = test_client.get(f"/sessions/{rid}").get_data(as_text=True)
    assert "Abrir en VS Code" in html and "Cerrar VS Code" in html
    assert '<a href="https://github.com/login/device"' in html
    assert "AB12-CD34" in html
    assert "Instala la extensión <b>Jupyter</b>" in html
    assert "Elige <b>Existing Jupyter Server…</b>" in html
