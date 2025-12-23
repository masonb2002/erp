# ERP Detailed Schema

This document defines a recommended normalized relational schema for a full ERP covering CRM, POS, Inventory and Accounting, with SSO integration and admin settings. Use this as the base for Postgres + Alembic migrations. Field types are Postgres-friendly; SQLModel / SQLAlchemy models can map to these types.

Notes:
- Primary keys are integer surrogate IDs by default.
- Use UUIDs where cross-service stable IDs are required (optional).
- Add `created_at`, `updated_at`, `created_by` and `updated_by` to important tables for auditing.

--

## Core auth / users
- users
  - id: serial PK
  - username: varchar
  - email: varchar, unique
  - name: varchar
  - sso_provider: varchar (e.g., "keycloak", "auth0")
  - sso_sub: varchar (subject from IdP) — used to map SSO users
  - roles: jsonb or relationship to `user_roles`
  - is_active: boolean
  - created_at, updated_at

- roles
  - id, name (e.g., admin, accountant, pos_user)

- user_roles (many-to-many)

## Settings / Admin
- settings
  - id, key (varchar unique), value (text)
  - used for SSO settings, site config, etc.

- audit_logs
  - id, actor_user_id, action, object_type, object_id, details(jsonb), created_at

## CRM
- contacts
  - id, name, email, phone, company_id (nullable), tags (array/text), created_at, updated_at

- companies
  - id, name, vat_number, address, phone, created_at

- contact_notes
  - id, contact_id FK, note_text, created_by, created_at

## Products & Inventory
- products
  - id, sku (unique), name, description, default_unit_price (numeric), barcode, active boolean

- product_variants (optional)
  - id, product_id, sku, attributes(jsonb), price

- warehouses
  - id, name, location

- stock_levels
  - id, product_id, warehouse_id, quantity (numeric), reserved (numeric), last_cost (numeric)
  - unique(product_id, warehouse_id)

- stock_movements
  - id, product_id, warehouse_id, change_qty (numeric), movement_type (enum: purchase, sale, adjustment, transfer), reference_id, note, created_at, created_by

- purchase_orders (optional)
  - id, supplier_company_id, expected_date, status

- purchase_order_lines
  - id, purchase_order_id, product_id, qty, unit_cost

Indexes: on `products.sku`, `stock_levels(product_id, warehouse_id)`, `stock_movements(product_id, created_at)`.

## POS / Sales
- pos_sessions
  - id, user_id, start_at, end_at, register_id, status

- pos_orders (sales receipts)
  - id, session_id, contact_id (customer), total_amount, subtotal, tax_amount, status, created_at

- pos_order_lines
  - id, pos_order_id, product_id, qty, unit_price, line_total, tax_rate

- payments
  - id, pos_order_id (nullable), invoice_id (nullable), amount, method (cash/card/stripe/etc), reference, paid_at, created_by

Behavior: creating a POS order will create `pos_order` + `pos_order_lines`, decrement `stock_levels` and insert `stock_movements`, and create accounting entries or payment records depending on configuration.

## Invoicing & Accounting (Double-entry basics)
Design a minimal double-entry model: Chart of Accounts, Journal Entries, Journal Lines.

- accounts (chart_of_accounts)
  - id, code (varchar), name, type (asset, liability, equity, income, expense), parent_id nullable, balance (computed/fast-cache)

- journal_entries
  - id, date, ref, description, created_by, posted boolean, posted_at

- journal_lines
  - id, journal_entry_id FK, account_id FK, debit numeric, credit numeric, description, contact_id nullable

- invoices (sales invoices)
  - id, contact_id, invoice_number, date, due_date, subtotal, tax, total, status (draft, posted, paid)

- invoice_items
  - id, invoice_id, product_id, qty, unit_price, tax_rate, line_total

- payments (can link to invoices)

Accounting flow:
- When invoice is posted: create a `journal_entry` with lines that debit Accounts Receivable and credit Sales (and tax liability accounts). When payment posted: create `journal_entry` moving cash/bank and reducing AR.

## Inventory accounting linkage
- On stock receipt (purchase), create journal entries to increase inventory asset and credit AP / cash per valuation method.
- Use `last_cost` or FIFO/LIFO strategy per configuration (advanced).

## Reports
- materialized or computed views recommended for heavy queries:
  - sales_by_date(date, total, cnt)
  - revenue_by_product(product_id, total)
  - stock_valuation(warehouse_id, total_value)

## Integrations & SSO
- sso_providers
  - id, name, discovery_url, client_id, client_secret(encrypted), authorize_url, token_url, default_scopes

- sso_mappings
  - user_id, provider_id, sub (IdP subject), external_email

Security notes: store `client_secret` encrypted at rest or in a secret store. Mask secrets in the admin UI. Restrict access to `/admin/*` endpoints to `admin` role.

## Recommended indices and constraints
- unique: `products.sku`, `accounts.code`, `contacts.email` (optional)
- foreign keys for all relationships
- indexes on date fields used in reports: `journal_entries.date`, `invoices.date`, `pos_orders.created_at`.

## Migration hints
- Start with Postgres. Convert existing SQLModel definitions into Alembic migrations.
- Create migrations for `accounts`, `journal_entries`, `journal_lines` before wiring posting logic.

--

## Example SQLModel classes (snippets)

```python
class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: str = Field(index=True, unique=True)
    name: str
    description: Optional[str] = None
    default_unit_price: Decimal = Field(sa_column=Column(Numeric(12,2)))

class StockLevel(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key='product.id')
    warehouse_id: int
    quantity: Decimal = Field(sa_column=Column(Numeric(12,3)))

class JournalEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    date: datetime
    ref: Optional[str]
    description: Optional[str]
    posted: bool = False

class JournalLine(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    journal_entry_id: int = Field(foreign_key='journalentry.id')
    account_id: int = Field(foreign_key='account.id')
    debit: Decimal = Field(sa_column=Column(Numeric(14,2)), default=0)
    credit: Decimal = Field(sa_column=Column(Numeric(14,2)), default=0)
```

## Next steps
- Review this schema and identify which tables need immediate implementation (MVP). I recommend MVP contains: `users` (SSO mapping), `contacts`, `products`, `stock_levels`, `stock_movements`, `pos_orders`/`pos_order_lines`, `invoices`/`invoice_items`, `accounts`, `journal_entries`/`journal_lines`, and `settings`.
- After approval, I'll scaffold Alembic migrations and convert current SQLModel models to Postgres-ready types.
