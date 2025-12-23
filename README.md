# Minimal ERP — End-user and Admin Guide

This repository contains a minimal ERP scaffold (CRM, POS, Inventory, Accounting) with SSO.

Quick start (Docker):

```powershell
cd "C:\Users\mbeveridge\Downloads\ERP"
docker compose up --build
```

Frontend: http://localhost:5173
Backend API: http://localhost:8000

End-user guide
- Login: click **Login with SSO**. Your identity provider will authenticate you and the app will create a user account if needed.
- Contacts: Manage customers and suppliers under **Contacts**.
- Products: Manage product list under **Products**.
- POS / Invoices: Create invoices and receipts under **Invoices** (POS flow will be added into UI).
- Reports: View simple sales totals under **Reports**.

Admin guide
- Access: Admin features are under **Admin** → **SSO Settings**. Admin endpoints require an admin user with `is_admin=true`.
- SSO Settings: Update SSO / OIDC discovery URL, client id, client secret, token/authorize endpoints, and `JWT_SECRET`.
- Protecting admin: Use RBAC to restrict endpoints; secrets are masked in the UI.

Developer notes
- Backend: `backend/` — FastAPI + SQLModel. Use `DATABASE_URL` env to point to Postgres.
- Frontend: `frontend/` — Vite + React. Run `npm install` then `npm run dev`.
- Migrations: `backend/alembic` — use Alembic with `DATABASE_URL` set to your Postgres.

Admin bootstrap
- To create an initial admin user and get a test JWT, run:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python scripts/create_admin.py
```

This prints a JWT you can use in requests as `Authorization: Bearer <token>` or by setting the `erp_token` cookie in your browser for testing admin flows.

If you want, I can:
- Add a POS checkout UI for end-users (touch-friendly), or
- Add admin user creation and user management UI, or
- Generate an initial Alembic migration file for the current models.
