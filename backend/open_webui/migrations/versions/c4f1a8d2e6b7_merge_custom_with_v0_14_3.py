"""CUSTOM: merge heads — custom merge (b3e9d71c4a58) + upstream v0.14.3 nonce table (a8c3e5f2d917)

Upstream v0.14.3 added a8c3e5f2d917 on top of 7d2f4b9c1e60, the same parent as our v0.14.1
merge revision. Joining them here keeps a single head: databases already at b3e9d71c4a58 only
run the nonce-table migration.

Revision ID: c4f1a8d2e6b7
Revises: b3e9d71c4a58, a8c3e5f2d917
Create Date: 2026-12-22 00:00:00.000000

"""

revision = 'c4f1a8d2e6b7'
down_revision = ('b3e9d71c4a58', 'a8c3e5f2d917')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
