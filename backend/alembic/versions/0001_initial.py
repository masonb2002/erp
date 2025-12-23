"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2025-12-23
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(), nullable=True),
        sa.Column('email', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('sso_provider', sa.String(), nullable=True),
        sa.Column('sso_sub', sa.String(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_admin', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'contact',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=True),
        sa.Column('phone', sa.String(), nullable=True),
        sa.Column('company_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'product',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('sku', sa.String(), nullable=True, index=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('default_unit_price', sa.Numeric(14, 2), nullable=True),
        sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
    )

    op.create_table(
        'warehouse',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('location', sa.String(), nullable=True),
    )

    op.create_table(
        'stocklevel',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('warehouse_id', sa.Integer(), nullable=False),
        sa.Column('quantity', sa.Numeric(18, 6), nullable=False, server_default='0'),
        sa.Column('reserved', sa.Numeric(18, 6), nullable=False, server_default='0'),
        sa.Column('last_cost', sa.Numeric(14, 4), nullable=True),
    )

    op.create_table(
        'stockmovement',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('warehouse_id', sa.Integer(), nullable=False),
        sa.Column('change_qty', sa.Numeric(18, 6), nullable=False),
        sa.Column('movement_type', sa.String(), nullable=True),
        sa.Column('reference_id', sa.Integer(), nullable=True),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'invoice',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('contact_id', sa.Integer(), nullable=False),
        sa.Column('invoice_number', sa.String(), nullable=True),
        sa.Column('date', sa.DateTime(), nullable=True),
        sa.Column('due_date', sa.DateTime(), nullable=True),
        sa.Column('subtotal', sa.Numeric(14, 2), nullable=True),
        sa.Column('tax', sa.Numeric(14, 2), nullable=True),
        sa.Column('total', sa.Numeric(14, 2), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
    )

    op.create_table(
        'invoiceitem',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('invoice_id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('qty', sa.Numeric(18, 6), nullable=False),
        sa.Column('unit_price', sa.Numeric(14, 2), nullable=False),
        sa.Column('line_total', sa.Numeric(14, 2), nullable=False),
    )

    op.create_table(
        'account',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('code', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('type', sa.String(), nullable=True),
    )

    op.create_table(
        'journalentry',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('date', sa.DateTime(), nullable=True),
        sa.Column('ref', sa.String(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('posted', sa.Boolean(), nullable=False, server_default=sa.text('false')),
    )

    op.create_table(
        'journalline',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('journal_entry_id', sa.Integer(), nullable=False),
        sa.Column('account_id', sa.Integer(), nullable=False),
        sa.Column('debit', sa.Numeric(14, 2), nullable=True),
        sa.Column('credit', sa.Numeric(14, 2), nullable=True),
    )

    op.create_table(
        'setting',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('key', sa.String(), nullable=False),
        sa.Column('value', sa.Text(), nullable=True),
    )


def downgrade():
    op.drop_table('setting')
    op.drop_table('journalline')
    op.drop_table('journalentry')
    op.drop_table('account')
    op.drop_table('invoiceitem')
    op.drop_table('invoice')
    op.drop_table('stockmovement')
    op.drop_table('stocklevel')
    op.drop_table('warehouse')
    op.drop_table('product')
    op.drop_table('contact')
    op.drop_table('user')
