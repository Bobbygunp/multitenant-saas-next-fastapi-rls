"""add invites and notes tables + rls

Revision ID: 9a1e4b2c1add
Revises: d5c1574f742f
Create Date: 2026-01-15 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '9a1e4b2c1add'
down_revision: Union[str, None] = 'd5c1574f742f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'invites',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('email', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('role', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('token', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('invited_by', sa.Integer(), nullable=False),
        sa.Column('accepted_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('accepted_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ),
        sa.ForeignKeyConstraint(['invited_by'], ['users.id'], ),
        sa.ForeignKeyConstraint(['accepted_by'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_invites_tenant_id'), 'invites', ['tenant_id'], unique=False)
    op.create_index(op.f('ix_invites_email'), 'invites', ['email'], unique=False)
    op.create_index(op.f('ix_invites_role'), 'invites', ['role'], unique=False)
    op.create_index(op.f('ix_invites_token'), 'invites', ['token'], unique=False)
    op.create_index(op.f('ix_invites_status'), 'invites', ['status'], unique=False)
    op.create_index(op.f('ix_invites_invited_by'), 'invites', ['invited_by'], unique=False)
    op.create_index(op.f('ix_invites_accepted_by'), 'invites', ['accepted_by'], unique=False)

    op.create_table(
        'notes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=True),
        sa.Column('body', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('created_by', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_notes_tenant_id'), 'notes', ['tenant_id'], unique=False)
    op.create_index(op.f('ix_notes_project_id'), 'notes', ['project_id'], unique=False)
    op.create_index(op.f('ix_notes_task_id'), 'notes', ['task_id'], unique=False)
    op.create_index(op.f('ix_notes_created_by'), 'notes', ['created_by'], unique=False)

    # Enable and enforce RLS
    op.execute("ALTER TABLE invites ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE notes ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE invites FORCE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE notes FORCE ROW LEVEL SECURITY;")

    # Policies: tenant isolation
    op.execute("DROP POLICY IF EXISTS tenant_isolation_invites ON invites;")
    op.execute("DROP POLICY IF EXISTS tenant_isolation_notes ON notes;")
    op.execute(
        """
        CREATE POLICY tenant_isolation_invites
        ON invites
        USING (tenant_id = current_setting('app.tenant_id', true)::int)
        WITH CHECK (tenant_id = current_setting('app.tenant_id', true)::int);
        """
    )
    op.execute(
        """
        CREATE POLICY tenant_isolation_notes
        ON notes
        USING (tenant_id = current_setting('app.tenant_id', true)::int)
        WITH CHECK (tenant_id = current_setting('app.tenant_id', true)::int);
        """
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation_invites ON invites;")
    op.execute("DROP POLICY IF EXISTS tenant_isolation_notes ON notes;")
    op.execute("ALTER TABLE invites NO FORCE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE notes NO FORCE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE invites DISABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE notes DISABLE ROW LEVEL SECURITY;")
    op.drop_index(op.f('ix_notes_created_by'), table_name='notes')
    op.drop_index(op.f('ix_notes_task_id'), table_name='notes')
    op.drop_index(op.f('ix_notes_project_id'), table_name='notes')
    op.drop_index(op.f('ix_notes_tenant_id'), table_name='notes')
    op.drop_table('notes')
    op.drop_index(op.f('ix_invites_accepted_by'), table_name='invites')
    op.drop_index(op.f('ix_invites_invited_by'), table_name='invites')
    op.drop_index(op.f('ix_invites_status'), table_name='invites')
    op.drop_index(op.f('ix_invites_token'), table_name='invites')
    op.drop_index(op.f('ix_invites_role'), table_name='invites')
    op.drop_index(op.f('ix_invites_email'), table_name='invites')
    op.drop_index(op.f('ix_invites_tenant_id'), table_name='invites')
    op.drop_table('invites')

