import sqlalchemy as sa
from alembic import op

revision = "003"
down_revision = "002"

def upgrade():
    op.add_column("chat_users", sa.Column("created_at", sa.TIMESTAMP(), nullable=True))
    op.add_column("servers", sa.Column("created_at", sa.TIMESTAMP(), nullable=True))
    op.add_column("messages", sa.Column("created_at", sa.TIMESTAMP(), nullable=True))
    op.add_column("messages", sa.Column("updated_at", sa.TIMESTAMP(), nullable=True))

def downgrade():
    op.drop_column("messages", "updated_at")
    op.drop_column("messages", "created_at")
    op.drop_column("servers", "created_at")
    op.drop_column("chat_users", "created_at")