"""A lab session opened in its owner's desktop VS Code.

The owner asks on the session page (routes.py). lab_sessions tells the
machine's agent to run the helper "vscode" (agent/vscode.py, installed on
the machine) in the lab for as long as wanted() says so; the agent says how
it goes with each report (record()), and the page shows it live (state(),
which reaches the page with the session's state). Closing it, turning
LAB_VSCODE_TUNNELS off or the end of the session stops the tunnel and takes
it off the owner's account.
"""

import re
from datetime import datetime

from flask import render_template
from splent_framework.db import db
from splent_framework.params import param
from splent_framework.services.BaseService import BaseService

from splent_io.splent_feature_auth.models import utcnow
from splent_io.splent_feature_lab_vscode.models import STATES, LabTunnel
from splent_io.splent_feature_lab_vscode.repositories import LabTunnelRepository

#: The helper's name on the machines (agent/vscode.py).
HELPER = "vscode"
#: What the agent may say: the code the owner gives GitHub, the link that
#: opens the tunnel.
CODE = re.compile(r"^[A-Z0-9]{4}-[A-Z0-9]{4}$")
LINK = re.compile(r"^https://vscode\.dev/tunnel/[\w./%~-]{1,250}$")
#: What the agent said is taken for this long: it says it again with each
#: report, every few seconds, while the tunnel is asked for.
FRESH_SECONDS = 60


def tunnels_allowed() -> bool:
    """Whether owners may open their sessions in desktop VS Code."""
    return bool(param("lab_vscode", "LAB_VSCODE_TUNNELS"))


def tunnel_name(reservation_id: int) -> str:
    """The name a session's tunnel takes in its owner's VS Code (the
    helper's tunnel_name says the same)."""
    return f"session-{int(reservation_id)}"


def ask_of(row) -> int | None:
    """What the agent is told: when its owner asked, in seconds (a new ask
    starts the tunnel anew); None for no tunnel."""
    if row is None or row.asked_at is None:
        return None
    return int((row.asked_at - datetime(1970, 1, 1)).total_seconds())


def clean_detail(state: str, detail) -> str:
    text = "".join(ch for ch in str(detail or "") if ch.isprintable()).strip()
    if state == "login":
        return text if CODE.match(text) else ""
    if state == "ready":
        return text if LINK.match(text) else ""
    if state == "failed":
        return text[:300]
    return ""


# -- what lab_sessions asks (register_lab_helper) ----------------------------


def wanted(r):
    """For lab_sessions: the ask the agent runs the tunnel of booking ``r``
    for, None when there is none or tunnels are off."""
    if not tunnels_allowed():
        return None
    return ask_of(db.session.get(LabTunnel, r.id))


def record(reservation_id: int, said: dict) -> None:
    """For lab_sessions: what the agent says of a session's tunnel, taken
    only when it is about this very ask (a report from before a new one
    says nothing of it). lab_sessions commits."""
    row = db.session.get(LabTunnel, reservation_id)
    if row is None:
        return
    state = said.get("state")
    if state in STATES and said.get("for") == ask_of(row):
        row.state = state
        row.detail = clean_detail(state, said.get("detail"))
        row.said_at = utcnow()


def state(r) -> dict:
    """For the session page: "off" (not asked, or tunnels off), else what
    the agent last said, "starting" until it says something."""
    row = db.session.get(LabTunnel, r.id)
    if row is None or not tunnels_allowed():
        return {"state": "off", "detail": ""}
    fresh = (
        row.said_at is not None
        and (utcnow() - row.said_at).total_seconds() < FRESH_SECONDS
    )
    if fresh and row.state in STATES:
        return {"state": row.state, "detail": row.detail}
    return {"state": "starting", "detail": ""}


def connect_card(reservation, session_state):
    """lab_sessions.session.connect: the VS Code part of the session page's
    «From your computer»."""
    from splent_io.splent_feature_reservations.forms import ActionForm

    helpers = (session_state or {}).get("helpers") or {}
    return render_template(
        "lab_vscode/connect.html",
        reservation=reservation,
        tunnels=tunnels_allowed(),
        tunnel=helpers.get(HELPER) or state(reservation),
        name=tunnel_name(reservation.id),
        console_ready=(session_state or {}).get("console") == "ready",
        action_form=ActionForm(),
    )


class LabVscodeService(BaseService):
    def __init__(self):
        super().__init__(LabTunnelRepository())

    def open(self, reservation) -> None:
        """Its owner asks to open the session in VS Code (again, if it was:
        the agent starts the tunnel anew)."""
        row = db.session.get(LabTunnel, reservation.id)
        if row is None:
            row = LabTunnel(reservation_id=reservation.id, asked_at=utcnow())
            db.session.add(row)
        row.asked_at = utcnow()
        row.state, row.detail, row.said_at = None, "", None
        db.session.commit()

    def close(self, reservation) -> None:
        """Its owner closes the tunnel: the agent stops it and takes it off
        their account."""
        row = db.session.get(LabTunnel, reservation.id)
        if row is not None:
            db.session.delete(row)
            db.session.commit()
