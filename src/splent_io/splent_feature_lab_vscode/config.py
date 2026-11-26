"""lab_vscode configuration.

LAB_VSCODE_TUNNELS (declared in [tool.splent.config_schema], bound at
runtime: the settings panel may change it): whether owners may open their
sessions in desktop VS Code. On by default, since a product selects this
feature to have it; turning it off closes the tunnels that are open. The
steps for VS Code's Jupyter extension stay either way.
"""


def inject_config(app):
    app.config.update({})
