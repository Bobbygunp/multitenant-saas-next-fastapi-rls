"""fix rls policies handle empty tenant context

Revision ID: 1671944d87a4
Revises: 66636146b415
Create Date: 2026-01-08 10:05:51.048901

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1671944d87a4'
down_revision: Union[str, None] = '66636146b415'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation_projects ON projects;")
    op.execute("DROP POLICY IF EXISTS tenant_isolation_tasks ON tasks;")

    op.execute("""
        CREATE POLICY tenant_isolation_projects
        ON projects
        USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        )
        WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        );
    """)

    op.execute("""
        CREATE POLICY tenant_isolation_tasks
        ON tasks
        USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        )
        WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
        );
    """)


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation_projects ON projects;")
    op.execute("DROP POLICY IF EXISTS tenant_isolation_tasks ON tasks;")

    # restore the previous policy (the one you had before)
    op.execute("""
    CREATE POLICY tenant_isolation_projects
    ON projects
    USING (
        tenant_id = current_setting('app.tenant_id', true)::int
    )
    WITH CHECK (
        tenant_id = current_setting('app.tenant_id', true)::int
    );
    """)

    op.execute("""
    CREATE POLICY tenant_isolation_tasks
    ON tasks
    USING (
        tenant_id = current_setting('app.tenant_id', true)::int
    )
    WITH CHECK (
        tenant_id = current_setting('app.tenant_id', true)::int
    );
    """)
