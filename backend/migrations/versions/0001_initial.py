"""initial schema

Revision ID: 0001
Revises:
"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

NOW = sa.text("CURRENT_TIMESTAMP")


def upgrade() -> None:
    op.create_table(
        "admin_users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True)),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_admin_users")),
        sa.UniqueConstraint("email", name=op.f("uq_admin_users_email")),
    )
    op.create_table(
        "contact_enquiries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("reference", sa.String(20), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("organisation", sa.String(150)),
        sa.Column("service", sa.String(80), nullable=False),
        sa.Column("budget", sa.String(60), nullable=False),
        sa.Column("subject", sa.String(150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(20), server_default="new", nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("ip_hash", sa.String(64)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_contact_enquiries")),
        sa.UniqueConstraint("reference", name=op.f("uq_contact_enquiries_reference")),
        sa.CheckConstraint("status in ('new','in_progress','replied','closed')", name=op.f("ck_contact_enquiries_status_valid")),
    )
    op.create_index("ix_contact_enquiries_created_at", "contact_enquiries", ["created_at"])
    op.create_index("ix_contact_enquiries_status", "contact_enquiries", ["status"])
    op.create_index("ix_contact_enquiries_email", "contact_enquiries", ["email"])
    op.create_index("ix_contact_enquiries_content_hash", "contact_enquiries", ["content_hash"])
    op.create_table(
        "bizflow_waitlist",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("ip_hash", sa.String(64)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_bizflow_waitlist")),
        sa.UniqueConstraint("email", name=op.f("uq_bizflow_waitlist_email")),
    )
    op.create_table(
        "community_members",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("consent_updates", sa.Boolean(), nullable=False),
        sa.Column("consent_text", sa.String(300), nullable=False),
        sa.Column("consented_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ip_hash", sa.String(64)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_community_members")),
        sa.UniqueConstraint("email", name=op.f("uq_community_members_email")),
    )
    op.create_table(
        "email_messages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("enquiry_id", sa.Uuid(), nullable=False),
        sa.Column("direction", sa.String(10), nullable=False),
        sa.Column("sender_email", sa.String(254), nullable=False),
        sa.Column("recipient_email", sa.String(254), nullable=False),
        sa.Column("subject", sa.String(200), nullable=False),
        sa.Column("message_body", sa.Text(), nullable=False),
        sa.Column("provider_message_id", sa.String(255)),
        sa.Column("delivery_status", sa.String(20), nullable=False),
        sa.Column("error_detail", sa.String(255)),
        sa.Column("idempotency_key", sa.String(64)),
        sa.Column("sent_by_admin_id", sa.Uuid()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_email_messages")),
        sa.ForeignKeyConstraint(["enquiry_id"], ["contact_enquiries.id"], name=op.f("fk_email_messages_enquiry_id_contact_enquiries"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["sent_by_admin_id"], ["admin_users.id"], name=op.f("fk_email_messages_sent_by_admin_id_admin_users"), ondelete="SET NULL"),
        sa.UniqueConstraint("enquiry_id", "idempotency_key", name=op.f("uq_email_messages_enquiry_idem")),
        sa.CheckConstraint("direction in ('inbound','outbound')", name=op.f("ck_email_messages_direction_valid")),
        sa.CheckConstraint("delivery_status in ('received','sending','accepted','delivered','bounced','failed')", name=op.f("ck_email_messages_delivery_valid")),
    )
    op.create_index("ix_email_messages_enquiry_id", "email_messages", ["enquiry_id"])
    op.create_table(
        "email_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("recipient", sa.String(254), nullable=False),
        sa.Column("subject", sa.String(200), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("error", sa.String(255)),
        sa.Column("provider_message_id", sa.String(255)),
        sa.Column("enquiry_id", sa.Uuid()),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_email_logs")),
        sa.ForeignKeyConstraint(["enquiry_id"], ["contact_enquiries.id"], name=op.f("fk_email_logs_enquiry_id_contact_enquiries"), ondelete="SET NULL"),
        sa.CheckConstraint("status in ('pending','accepted','failed')", name=op.f("ck_email_logs_status_valid")),
    )
    op.create_index("ix_email_logs_created_at", "email_logs", ["created_at"])
    op.create_index("ix_email_logs_enquiry_id", "email_logs", ["enquiry_id"])


def downgrade() -> None:
    for t in ("email_logs", "email_messages", "community_members", "bizflow_waitlist", "contact_enquiries", "admin_users"):
        op.drop_table(t)
