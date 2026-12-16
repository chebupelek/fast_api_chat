from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"


def upgrade():
    op.create_table("servers",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("owner_id", sa.Integer, sa.ForeignKey("chat_users.id"), nullable=False))
    op.create_table("members",
        sa.Column("server_id", sa.Integer, sa.ForeignKey("servers.id"), primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("chat_users.id"), primary_key=True))
    op.create_table("channels",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("server_id", sa.Integer, sa.ForeignKey("servers.id"), nullable=False),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.UniqueConstraint("server_id", "name"))
    op.create_table("messages",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("channel_id", sa.Integer, sa.ForeignKey("channels.id"), nullable=False),
        sa.Column("author_id", sa.Integer, sa.ForeignKey("chat_users.id"), nullable=False),
        sa.Column("text", sa.Text, nullable=False))
    op.create_index("ix_message_history", "messages", ["channel_id", "id"])


def downgrade():
    for table in ("messages", "channels", "members", "servers"):
        op.drop_table(table)