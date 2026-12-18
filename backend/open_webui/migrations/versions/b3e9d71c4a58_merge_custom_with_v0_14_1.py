"""CUSTOM: merge heads — custom chain (f1c8e3a7b250) + upstream v0.14.1 chain (7d2f4b9c1e60)

Both branches start from upstream v0.13.5's last revision (5e7a2c9d4b13). A merge revision
(instead of re-parenting) keeps databases that already applied the custom migrations correct:
upgrading runs the fourteen upstream v0.14.x migrations they have not seen yet, then lands here.

Revision ID: b3e9d71c4a58
Revises: f1c8e3a7b250, 7d2f4b9c1e60
Create Date: 2026-12-17 00:00:00.000000

"""

revision = 'b3e9d71c4a58'
down_revision = ('f1c8e3a7b250', '7d2f4b9c1e60')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
