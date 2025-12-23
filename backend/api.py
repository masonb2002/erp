from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict
from sqlmodel import select
from db import get_session, engine
from sqlmodel import Session
import models
from auth import require_admin, get_current_user

router = APIRouter()


@router.get("/crm/contacts", response_model=List[models.Contact])
def list_contacts(session: Session = Depends(get_session)):
    return session.exec(select(models.Contact)).all()


@router.post("/crm/contacts", response_model=models.Contact)
def create_contact(contact: models.Contact, session: Session = Depends(get_session)):
    session.add(contact)
    session.commit()
    session.refresh(contact)
    return contact


@router.put("/crm/contacts/{contact_id}", response_model=models.Contact)
def update_contact(contact_id: int, contact: models.Contact, session: Session = Depends(get_session)):
    db = session.get(models.Contact, contact_id)
    if not db:
        raise HTTPException(status_code=404, detail="Contact not found")
    db.name = contact.name
    db.email = contact.email
    db.phone = contact.phone
    session.add(db)
    session.commit()
    session.refresh(db)
    return db


@router.get("/pos/products", response_model=List[models.Product])
def list_products(session: Session = Depends(get_session)):
    return session.exec(select(models.Product)).all()


@router.post("/pos/products", response_model=models.Product)
def create_product(product: models.Product, session: Session = Depends(get_session)):
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.put("/pos/products/{product_id}", response_model=models.Product)
def update_product(product_id: int, product: models.Product, session: Session = Depends(get_session)):
    db = session.get(models.Product, product_id)
    if not db:
        raise HTTPException(status_code=404, detail="Product not found")
    db.name = product.name
    db.sku = product.sku
    db.default_unit_price = product.default_unit_price
    db.active = product.active
    session.add(db)
    session.commit()
    session.refresh(db)
    return db


@router.post("/invoices")
def create_invoice(payload: Dict, session: Session = Depends(get_session)):
    contact_id = payload.get("contact_id")
    items = payload.get("items", [])
    if not contact_id or not items:
        raise HTTPException(status_code=400, detail="contact_id and items required")
    invoice = models.Invoice(contact_id=contact_id)
    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    total = 0
    for it in items:
        qty = it.get("quantity", 1)
        unit = it.get("unit_price", 0)
        line_total = float(qty) * float(unit)
        inv_item = models.InvoiceItem(invoice_id=invoice.id, product_id=int(it.get("product_id")), qty=qty, unit_price=unit, line_total=line_total)
        session.add(inv_item)
        total += line_total
    invoice.total = total
    session.add(invoice)
    session.commit()
    return {"id": invoice.id, "total": invoice.total}


@router.get("/invoices")
def list_invoices(session: Session = Depends(get_session)):
    invoices = session.exec(select(models.Invoice)).all()
    out = []
    for inv in invoices:
        items = session.exec(select(models.InvoiceItem).where(models.InvoiceItem.invoice_id == inv.id)).all()
        out.append({"id": inv.id, "contact_id": inv.contact_id, "total": inv.total, "items": [i.dict() for i in items]})
    return out


@router.get("/reports/sales")
def sales_report(session: Session = Depends(get_session)):
    invoices = session.exec(select(models.Invoice)).all()
    total = sum(float(inv.total or 0) for inv in invoices)
    return {"total_sales": total}


@router.get('/admin/sso')
def admin_get_sso(session: Session = Depends(get_session), _admin = Depends(require_admin)):
    keys = ['OAUTH_DISCOVERY_URL','OAUTH_CLIENT_ID','OAUTH_CLIENT_SECRET','OAUTH_AUTHORIZE_URL','OAUTH_TOKEN_URL','JWT_SECRET']
    out = {}
    for k in keys:
        s = session.exec(select(models.Setting).where(models.Setting.key == k)).first()
        out[k] = s.value if s else None
    return out


@router.post('/admin/sso')
def admin_set_sso(payload: Dict, session: Session = Depends(get_session), _admin = Depends(require_admin)):
    for k,v in payload.items():
        s = session.exec(select(models.Setting).where(models.Setting.key == k)).first()
        if s:
            s.value = v
            session.add(s)
        else:
            s = models.Setting(key=k, value=v)
            session.add(s)
    session.commit()
    return {'status':'ok'}


@router.get('/admin/users', response_model=List[models.User])
def admin_list_users(session: Session = Depends(get_session), _admin = Depends(require_admin)):
    return session.exec(select(models.User)).all()


@router.post('/admin/users', response_model=models.User)
def admin_create_user(payload: Dict, session: Session = Depends(get_session), _admin = Depends(require_admin)):
    # payload: {name, email, is_admin}
    name = payload.get('name')
    email = payload.get('email')
    is_admin = bool(payload.get('is_admin', False))
    if not email:
        raise HTTPException(status_code=400, detail='email required')
    user = models.User(name=name, email=email, is_admin=is_admin)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.put('/admin/users/{user_id}', response_model=models.User)
def admin_update_user(user_id: int, payload: Dict, session: Session = Depends(get_session), _admin = Depends(require_admin)):
    user = session.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    if 'name' in payload:
        user.name = payload.get('name')
    if 'email' in payload:
        user.email = payload.get('email')
    if 'is_admin' in payload:
        user.is_admin = bool(payload.get('is_admin'))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
