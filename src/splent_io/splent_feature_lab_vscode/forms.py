from flask_wtf import FlaskForm
from wtforms import SubmitField


class SplentFeatureLabVscodeForm(FlaskForm):
    submit = SubmitField("Save splent_feature_lab_vscode")
