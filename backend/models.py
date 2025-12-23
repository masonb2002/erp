from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: Optional[str] = None
    email: Optional[str] = None
    name: Optional[str] = None
    sso_provider: Optional[str] = None
    sso_sub: Optional[str] = None
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Contact(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company_id: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: Optional[str] = Field(index=True)
    name: str
    description: Optional[str] = None
    default_unit_price: Optional[Decimal] = None
    active: bool = True


class Warehouse(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    location: Optional[str] = None


class StockLevel(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int
    warehouse_id: int
    quantity: Decimal = Field(default=0)
    reserved: Decimal = Field(default=0)
    last_cost: Optional[Decimal] = None


class StockMovement(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int
    warehouse_id: int
    change_qty: Decimal
    movement_type: Optional[str] = None
    reference_id: Optional[int] = None
    note: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Invoice(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    contact_id: int
    invoice_number: Optional[str] = None
    date: datetime = Field(default_factory=datetime.utcnow)
    due_date: Optional[datetime] = None
    subtotal: Optional[Decimal] = None
    tax: Optional[Decimal] = None
    total: Optional[Decimal] = None
    status: Optional[str] = "draft"


class InvoiceItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    invoice_id: int
    product_id: int
    qty: Decimal
    unit_price: Decimal
    line_total: Decimal


class Account(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str
    name: str
    type: Optional[str] = None


class JournalEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    date: datetime = Field(default_factory=datetime.utcnow)
    ref: Optional[str] = None
    description: Optional[str] = None
    posted: bool = Field(default=False)


class JournalLine(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    journal_entry_id: int
    account_id: int
    debit: Optional[Decimal] = None
    credit: Optional[Decimal] = None


class Setting(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    key: str
    value: Optional[str] = None
