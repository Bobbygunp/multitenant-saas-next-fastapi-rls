"""enable rls on projects and tasks

Revision ID: 66636146b415
Revises: a988debe33c6
Create Date: 2026-01-08 08:50:47.391414

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '66636146b415'
down_revision: Union[str, None] = 'a988debe33c6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    #Enabling RLS
    op.execute("ALTER TABLE projects ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;")

    #Enforcing RLS even for the table owner
    op.execute("ALTER TABLE projects FORCE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE tasks FORCE ROW LEVEL SECURITY;")

    #Drop if exists
    op.execute("DROP POLICY IF EXISTS tenant_isolation_projects ON projects;")
    op.execute("DROP POLICY IF EXISTS tenant_isolation_tasks ON tasks;")

    #Policy is to only see rows where tenant_id == current tenant context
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


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation_projects ON projects;")
    op.execute("DROP POLICY IF EXISTS tenant_isolation_tasks ON tasks;")

    op.execute("ALTER TABLE projects NO FORCE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE tasks NO FORCE ROW LEVEL SECURITY;")

    op.execute("ALTER TABLE projects DISABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE tasks DISABLE ROW LEVEL SECURITY;")
