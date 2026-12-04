"""CUSTOM: merge heads — custom chain (a7d4e2c19b60) + upstream v0.13.5 chain (5e7a2c9d4b13)

Both branches start from 9f6c2a8d1b43. A merge revision (instead of re-parenting) keeps
databases that already applied the custom migrations correct: upgrading runs the four
upstream v0.13.5 migrations they have not seen yet, then lands here.

Revision ID: f1c8e3a7b250
Revises: a7d4e2c19b60, 5e7a2c9d4b13
Create Date: 2026-12-04 00:00:00.000000

"""

revision = 'f1c8e3a7b250'
down_revision = ('a7d4e2c19b60', '5e7a2c9d4b13')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
