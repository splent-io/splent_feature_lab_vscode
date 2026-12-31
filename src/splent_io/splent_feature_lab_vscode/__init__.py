"""lab_vscode: a lab session opened in its owner's desktop VS Code.

On the session page (lab_sessions' «From your computer») its owner presses
«Open in VS Code»: the machine's agent runs VS Code's tunnel in the lab, as
them (the helper agent/vscode.py, which the machines' admin installs beside
lab_sessions' agent), they sign in with GitHub, and their VS Code reaches
the lab through Microsoft's tunnel service, not through the portal's
gateway. The same card explains, step by step, how VS Code's Jupyter
extension runs notebooks in the session with its address. See services.py.
"""

from splent_framework.blueprints.base_blueprint import create_blueprint
from splent_framework.hooks.template_hooks import register_template_hook
from splent_framework.services.service_locator import register_service

from splent_io.splent_feature_lab_vscode.hooks import connect_card
from splent_io.splent_feature_lab_vscode.services import (
    HELPER,
    LabVscodeService,
    record,
    state,
    wanted,
)

lab_vscode_bp = create_blueprint(__name__)


def init_feature(app):
    from splent_io.splent_feature_lab_sessions.services import register_lab_helper

    register_service(app, "LabVscodeService", LabVscodeService)
    register_lab_helper(HELPER, wanted, record, state)
    register_template_hook("lab_sessions.session.connect", connect_card, order=50)


def inject_context_vars(app):
    return {}
