"""Merge transactions and income migrations"""
from alembic import op
import sqlalchemy as sa

revision = '77f056580e11'
down_revision = ('2f81032e7f76', '0002_create_income_table')
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    pass
