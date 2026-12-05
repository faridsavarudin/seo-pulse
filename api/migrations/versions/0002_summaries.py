"""create summaries"""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.create_table(
        "summaries",
        sa.Column("day", sa.Date, primary_key=True),
        sa.Column("text", sa.String, nullable=False),
    )


def downgrade():
    op.drop_table("summaries")
