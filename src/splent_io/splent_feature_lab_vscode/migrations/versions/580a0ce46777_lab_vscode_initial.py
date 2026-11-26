"""lab_vscode initial

Revision ID: 580a0ce46777
Revises:
Create Date: 2026-11-26 22:30:00.000000

A session's VS Code tunnel: when its owner asked for it, and how it goes.
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "580a0ce46777"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "lab_vscode_tunnel",
        sa.Column("reservation_id", sa.Integer(), nullable=False),
        sa.Column("asked_at", sa.DateTime(), nullable=False),
        sa.Column("state", sa.String(length=10), nullable=True),
        sa.Column("detail", sa.String(length=300), nullable=False, server_default=""),
        sa.Column("said_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["reservation_id"], ["reservation.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("reservation_id"),
    )


def downgrade():
    op.drop_table("lab_vscode_tunnel")
