"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-03-28
"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('leads',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('first_name', sa.String(100)),
        sa.Column('last_name', sa.String(100)),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('company', sa.String(255)),
        sa.Column('title', sa.String(255)),
        sa.Column('linkedin_url', sa.String(500)),
        sa.Column('phone', sa.String(50)),
        sa.Column('location', sa.String(255)),
        sa.Column('industry', sa.String(255)),
        sa.Column('apollo_id', sa.String(100), unique=True),
        sa.Column('verified', sa.Boolean, default=False),
        sa.Column('custom_fields', sa.JSON),
        sa.Column('notes', sa.Text),
        sa.Column('created_at', sa.DateTime(timezone=True)),
    )
    op.create_index('ix_leads_email', 'leads', ['email'])
    op.create_index('ix_leads_apollo_id', 'leads', ['apollo_id'])

    op.create_table('email_accounts',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('label', sa.String(255)),
        sa.Column('email_address', sa.String(255), nullable=False, unique=True),
        sa.Column('provider', sa.String(20)),
        sa.Column('gmail_credentials', sa.JSON),
        sa.Column('smtp_host', sa.String(255)),
        sa.Column('smtp_port', sa.Integer),
        sa.Column('smtp_username', sa.String(255)),
        sa.Column('smtp_password_enc', sa.String(512)),
        sa.Column('imap_host', sa.String(255)),
        sa.Column('imap_port', sa.Integer, default=993),
        sa.Column('daily_limit', sa.Integer, default=40),
        sa.Column('sent_today', sa.Integer, default=0),
        sa.Column('active', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True)),
    )

    op.create_table('campaigns',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('status', sa.String(20), default='draft'),
        sa.Column('from_name', sa.String(255)),
        sa.Column('reply_to', sa.String(255)),
        sa.Column('calendly_link', sa.String(500)),
        sa.Column('ai_personalization', sa.Boolean, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True)),
    )

    op.create_table('sequence_steps',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('campaign_id', sa.String(36), sa.ForeignKey('campaigns.id'), nullable=False),
        sa.Column('step_number', sa.Integer),
        sa.Column('day_offset', sa.Integer, default=0),
        sa.Column('subject', sa.String(500)),
        sa.Column('body_html', sa.Text),
    )

    op.create_table('campaign_leads',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('campaign_id', sa.String(36), sa.ForeignKey('campaigns.id'), nullable=False),
        sa.Column('lead_id', sa.String(36), sa.ForeignKey('leads.id'), nullable=False),
        sa.Column('current_step', sa.Integer, default=0),
        sa.Column('status', sa.String(20), default='active'),
        sa.Column('next_send_at', sa.DateTime(timezone=True)),
        sa.Column('enrolled_at', sa.DateTime(timezone=True)),
    )

    op.create_table('email_events',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('campaign_lead_id', sa.String(36), sa.ForeignKey('campaign_leads.id'), nullable=False),
        sa.Column('event_type', sa.String(20)),
        sa.Column('tracking_token', sa.String(64), unique=True),
        sa.Column('step_number', sa.Integer),
        sa.Column('link_url', sa.String(2000)),
        sa.Column('occurred_at', sa.DateTime(timezone=True)),
    )

    op.create_table('inbound_replies',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('campaign_lead_id', sa.String(36), sa.ForeignKey('campaign_leads.id'), nullable=False),
        sa.Column('message_id', sa.String(500), unique=True),
        sa.Column('from_email', sa.String(255)),
        sa.Column('subject', sa.String(500)),
        sa.Column('raw_body', sa.Text),
        sa.Column('received_at', sa.DateTime(timezone=True)),
        sa.Column('intent', sa.String(30)),
        sa.Column('intent_confidence', sa.String(20)),
        sa.Column('intent_summary', sa.Text),
        sa.Column('ai_draft', sa.Text),
        sa.Column('draft_status', sa.String(20), default='pending_review'),
        sa.Column('reviewed_at', sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    op.drop_table('inbound_replies')
    op.drop_table('email_events')
    op.drop_table('campaign_leads')
    op.drop_table('sequence_steps')
    op.drop_table('campaigns')
    op.drop_table('email_accounts')
    op.drop_index('ix_leads_apollo_id', 'leads')
    op.drop_index('ix_leads_email', 'leads')
    op.drop_table('leads')
