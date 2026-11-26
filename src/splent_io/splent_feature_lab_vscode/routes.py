from flask import render_template
from splent_io.splent_feature_lab_vscode import lab_vscode_bp


@lab_vscode_bp.route("/lab_vscode", methods=["GET"])
def index():
    return render_template("lab_vscode/index.html")
