"""spojene migracije A7 i B3

Revision ID: 325cbcd911ba
Revises: 26737fddc138, b53c79d19b0b
Create Date: 2026-12-18 17:49:19.314626

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '325cbcd911ba'
down_revision = ('26737fddc138', 'b53c79d19b0b')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
