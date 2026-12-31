"""lab_vscode's card on the session page, for lab_sessions' slot
lab_sessions.session.connect (registered in __init__.py)."""

from flask import render_template

from splent_io.splent_feature_lab_vscode.services import (
    HELPER,
    state,
    tunnel_name,
    tunnels_allowed,
)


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
