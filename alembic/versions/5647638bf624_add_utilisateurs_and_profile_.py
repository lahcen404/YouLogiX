
"""add utilisateurs and profile relationships

Revision ID: 5647638bf624
Revises: 8cbdeddb8ff2
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "5647638bf624"
down_revision: Union[str, Sequence[str], None] = "8cbdeddb8ff2"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "utilisateurs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column(
            "role",
            sa.Enum(
                "MANAGER", "DRIVER", "SENDER", "RECIPIENT",
                name="user_role",
            ),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_utilisateurs_email",
        "utilisateurs",
        ["email"],
        unique=True,
    )

    op.add_column(
        "clients",
        sa.Column("user_id", sa.Integer(), nullable=True),
    )
    op.create_unique_constraint(
        "uq_clients_user_id", "clients", ["user_id"]
    )
    op.create_foreign_key(
        "fk_clients_user_id_utilisateurs",
        "clients",
        "utilisateurs",
        ["user_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.add_column(
        "livreurs",
        sa.Column("user_id", sa.Integer(), nullable=True),
    )
    op.create_unique_constraint(
        "uq_livreurs_user_id", "livreurs", ["user_id"]
    )
    op.create_foreign_key(
        "fk_livreurs_user_id_utilisateurs",
        "livreurs",
        "utilisateurs",
        ["user_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_livreurs_user_id_utilisateurs",
        "livreurs",
        type_="foreignkey",
    )
    op.drop_constraint(
        "uq_livreurs_user_id",
        "livreurs",
        type_="unique",
    )
    op.drop_column("livreurs", "user_id")

    op.drop_constraint(
        "fk_clients_user_id_utilisateurs",
        "clients",
        type_="foreignkey",
    )
    op.drop_constraint(
        "uq_clients_user_id",
        "clients",
        type_="unique",
    )
    op.drop_column("clients", "user_id")

    op.drop_index(
        "ix_utilisateurs_email",
        table_name="utilisateurs",
    )
    op.drop_table("utilisateurs")
