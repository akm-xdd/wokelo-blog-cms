"""convert to timestamptz

Revision ID: 83f3f1d27250
Revises: 4e7e2da533ca
Create Date: 2025-11-27 19:18:16.080453

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa



# revision identifiers, used by Alembic.
revision: str = '83f3f1d27250'
down_revision: Union[str, Sequence[str], None] = '4e7e2da533ca'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute("""
        ALTER TABLE posts 
        ALTER COLUMN created_at TYPE TIMESTAMPTZ USING created_at AT TIME ZONE 'UTC',
        ALTER COLUMN updated_at TYPE TIMESTAMPTZ USING updated_at AT TIME ZONE 'UTC',
        ALTER COLUMN published_at TYPE TIMESTAMPTZ USING published_at AT TIME ZONE 'UTC'
    """)

    op.execute("""
        ALTER TABLE post_activity_logs
        ALTER COLUMN created_at TYPE TIMESTAMPTZ USING created_at AT TIME ZONE 'UTC'
    """)

    op.execute("""
        ALTER TABLE primary_tags
        ALTER COLUMN created_at TYPE TIMESTAMPTZ USING created_at AT TIME ZONE 'UTC'
    """)

    op.execute("""
        ALTER TABLE industries
        ALTER COLUMN created_at TYPE TIMESTAMPTZ USING created_at AT TIME ZONE 'UTC'
    """)

def downgrade():
    op.execute("ALTER TABLE posts ALTER COLUMN created_at TYPE TIMESTAMP, ALTER COLUMN updated_at TYPE TIMESTAMP, ALTER COLUMN published_at TYPE TIMESTAMP")
    op.execute("ALTER TABLE post_activity_logs ALTER COLUMN created_at TYPE TIMESTAMP")
    op.execute("ALTER TABLE primary_tags ALTER COLUMN created_at TYPE TIMESTAMP")
    op.execute("ALTER TABLE industries ALTER COLUMN created_at TYPE TIMESTAMP")