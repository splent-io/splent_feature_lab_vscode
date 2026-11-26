from flask import abort, redirect, request, url_for
from flask_login import current_user, login_required

from splent_io.splent_feature_lab_vscode import lab_vscode_bp
from splent_io.splent_feature_lab_vscode.services import (
    LabVscodeService,
    tunnels_allowed,
)

tunnels = LabVscodeService()


@lab_vscode_bp.route("/sessions/<int:reservation_id>/vscode", methods=["POST"])
@login_required
def vscode(reservation_id):
    """Open the session in its owner's desktop VS Code: the agent starts a
    VS Code tunnel in the lab (again, if it was). With ``close``, close it:
    the agent stops it and takes it off their account."""
    from splent_io.splent_feature_lab_sessions.services import session_of
    from splent_io.splent_feature_reservations.forms import ActionForm

    if not ActionForm().validate_on_submit():
        abort(400)
    reservation, on = session_of(current_user, reservation_id)
    if reservation is None:
        abort(404)
    if not on:
        abort(409)
    if request.form.get("close"):
        tunnels.close(reservation)
    elif tunnels_allowed():
        tunnels.open(reservation)
    else:
        abort(404)
    return redirect(
        url_for("lab_sessions.session", reservation_id=reservation.id) + "#vscode"
    )
