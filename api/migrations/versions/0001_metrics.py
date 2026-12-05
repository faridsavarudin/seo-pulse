"""create metrics"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade():
    op.create_table(
        "metrics",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("day", sa.Date, nullable=False),
        sa.Column("source", sa.String, nullable=False),
        sa.Column("clicks", sa.Integer, nullable=False),
        sa.Column("impressions", sa.Integer, nullable=False),
        sa.UniqueConstraint("day", "source"),
    )


def downgrade():
    op.drop_table("metrics")
