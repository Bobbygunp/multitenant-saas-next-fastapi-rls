"""audit_logs RLS: split SELECT and INSERT policies

Revision ID: c3a5e7f1d2b4
Revises: b0f4d2c3e1a0
Create Date: 2026-01-15 21:18:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "c3a5e7f1d2b4"
down_revision: Union[str, None] = "b0f4d2c3e1a0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop prior consolidated policy
    op.execute("DROP POLICY IF EXISTS tenant_isolation_audit ON audit_logs;")

    # Explicit SELECT policy: tenant rows only
    op.execute(
        """
        CREATE POLICY audit_logs_select
        ON audit_logs
        FOR SELECT
        USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        );
        """
    )

    # Explicit INSERT policy: allow tenant rows or system-scope (NULL tenant)
    op.execute(
        """
        CREATE POLICY audit_logs_insert
        ON audit_logs
        FOR INSERT
        WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            OR tenant_id IS NULL
        );
        """
    )

    # Optional UPDATE/DELETE (not used in app, but safe defaults)
    op.execute(
        """
        CREATE POLICY audit_logs_update
        ON audit_logs
        FOR UPDATE
        USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int)
        WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        );
        """
    )
    op.execute(
        """
        CREATE POLICY audit_logs_delete
        ON audit_logs
        FOR DELETE
        USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int);
        """
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS audit_logs_delete ON audit_logs;")
    op.execute("DROP POLICY IF EXISTS audit_logs_update ON audit_logs;")
    op.execute("DROP POLICY IF EXISTS audit_logs_insert ON audit_logs;")
    op.execute("DROP POLICY IF EXISTS audit_logs_select ON audit_logs;")

    # Restore the consolidated policy that allows NULL tenant inserts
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

