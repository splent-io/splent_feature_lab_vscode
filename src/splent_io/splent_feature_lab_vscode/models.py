"""A session's VS Code tunnel: when its owner asked for it, and how it goes
as the machine's agent says."""

from splent_framework.db import db

#: What the agent says of a tunnel: being set up, waiting for its owner to
#: sign in with GitHub, open, or stopped.
STATES = ("starting", "login", "ready", "failed")


class LabTunnel(db.Model):
    __tablename__ = "lab_vscode_tunnel"

    reservation_id = db.Column(
        db.Integer,
        db.ForeignKey("reservation.id", ondelete="CASCADE"),
        primary_key=True,
    )
    #: When its owner asked for it: asking again starts it anew.
    asked_at = db.Column(db.DateTime, nullable=False)
    #: What the agent last said of this very ask (STATES), with its detail:
    #: the code its owner gives GitHub, the link that opens it, or why it
    #: failed; and when it said it.
    state = db.Column(db.String(10), nullable=True)
    detail = db.Column(db.String(300), nullable=False, default="")
    said_at = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f"LabTunnel<{self.reservation_id} {self.state}>"
