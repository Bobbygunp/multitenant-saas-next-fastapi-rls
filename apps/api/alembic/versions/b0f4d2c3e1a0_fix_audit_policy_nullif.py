"""fix audit_logs RLS: safe NULLIF around current_setting

Revision ID: b0f4d2c3e1a0
Revises: 8b2e0d1d4c10
Create Date: 2026-01-15 21:05:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b0f4d2c3e1a0"
down_revision: Union[str, None] = "8b2e0d1d4c10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Recreate audit_logs policy using NULLIF to avoid casting '' to int
    op.execute("DROP POLICY IF EXISTS tenant_isolation_audit ON audit_logs;")
    op.execute(
        """
        CREATE POLICY tenant_isolation_audit
        ON audit_logs
        USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        )
        WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            OR tenant_id IS NULL
        );
        """
    )


def downgrade() -> None:
    # Restore the previous policy that did not guard against empty current_setting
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

