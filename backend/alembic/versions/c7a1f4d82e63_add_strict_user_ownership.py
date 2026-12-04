"""add strict user ownership

Revision ID: c7a1f4d82e63
Revises: 3e3d8f0f81ad
Create Date: 2026-12-04

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c7a1f4d82e63"
down_revision: Union[str, None] = "3e3d8f0f81ad"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("projects", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column("inspections", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column("images", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column("defects", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column("reports", sa.Column("user_id", sa.Uuid(), nullable=True))

    op.execute("UPDATE projects SET user_id = created_by")
    op.execute("""
        UPDATE inspections
        SET user_id = (
            SELECT projects.created_by FROM projects WHERE projects.id = inspections.project_id
        )
    """)
    op.execute("""
        UPDATE images
        SET user_id = (
            SELECT projects.created_by
            FROM inspections JOIN projects ON projects.id = inspections.project_id
            WHERE inspections.id = images.inspection_id
        )
    """)
    op.execute("""
        UPDATE defects
        SET user_id = (
            SELECT projects.created_by FROM projects WHERE projects.id = defects.project_id
        )
    """)
    op.execute("""
        UPDATE reports
        SET user_id = (
            SELECT projects.created_by FROM projects WHERE projects.id = reports.project_id
        )
    """)

    with op.batch_alter_table("projects") as batch_op:
        batch_op.alter_column("user_id", existing_type=sa.Uuid(), nullable=False)
        batch_op.create_foreign_key("fk_projects_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")

    with op.batch_alter_table("inspections") as batch_op:
        batch_op.alter_column("user_id", existing_type=sa.Uuid(), nullable=False)
        batch_op.create_foreign_key("fk_inspections_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")

    with op.batch_alter_table("images") as batch_op:
        batch_op.alter_column("user_id", existing_type=sa.Uuid(), nullable=False)
        batch_op.create_foreign_key("fk_images_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")

    with op.batch_alter_table("defects") as batch_op:
        batch_op.alter_column("user_id", existing_type=sa.Uuid(), nullable=False)
        batch_op.create_foreign_key("fk_defects_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")

    with op.batch_alter_table("reports") as batch_op:
        batch_op.alter_column("user_id", existing_type=sa.Uuid(), nullable=False)
        batch_op.create_foreign_key("fk_reports_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")


def downgrade() -> None:
    for table, constraint in (
        ("reports", "fk_reports_user_id_users"),
        ("defects", "fk_defects_user_id_users"),
        ("images", "fk_images_user_id_users"),
        ("inspections", "fk_inspections_user_id_users"),
        ("projects", "fk_projects_user_id_users"),
    ):
        with op.batch_alter_table(table) as batch_op:
            batch_op.drop_constraint(constraint, type_="foreignkey")
            batch_op.drop_column("user_id")
