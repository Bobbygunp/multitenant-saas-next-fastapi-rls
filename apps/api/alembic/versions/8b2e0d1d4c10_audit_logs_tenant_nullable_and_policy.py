"""audit_logs tenant nullable and policy

Revision ID: 8b2e0d1d4c10
Revises: 7f1b0a9d2abc
Create Date: 2026-01-15 13:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8b2e0d1d4c10'
down_revision: Union[str, None] = '7f1b0a9d2abc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Make tenant_id nullable for system-scope audit rows
    op.alter_column('audit_logs', 'tenant_id', existing_type=sa.Integer(), nullable=True)

    # Recreate RLS policy to allow INSERTs with tenant_id IS NULL, but not visible via SELECT
    op.execute("DROP POLICY IF EXISTS tenant_isolation_audit ON audit_logs;")
    op.execute(
        """
        CREATE POLICY tenant_isolation_audit
        ON audit_logs
        USING (tenant_id = current_setting('app.tenant_id', true)::int)
        WITH CHECK (
            tenant_id = current_setting('app.tenant_id', true)::int
            OR tenant_id IS NULL
        );
        """
    )


def downgrade() -> None:
    # Restore original policy (no NULL tenant rows allowed)
    op.execute("DROP POLICY IF EXISTS tenant_isolation_audit ON audit_logs;")
    op.execute(
        """
        CREATE POLICY tenant_isolation_audit
        ON audit_logs
        USING (tenant_id = current_setting('app.tenant_id', true)::int)
        WITH CHECK (tenant_id = current_setting('app.tenant_id', true)::int);
        """
    )
    # Set NOT NULL again (will fail if NULL rows exist)
    op.alter_column('audit_logs', 'tenant_id', existing_type=sa.Integer(), nullable=False)

