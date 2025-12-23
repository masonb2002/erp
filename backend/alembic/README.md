Alembic setup

Run these commands from the `backend` folder to create migrations:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
# initialize alembic (if not already)
alembic -c alembic.ini revision --autogenerate -m "initial"
alembic -c alembic.ini upgrade head
```

Make sure `DATABASE_URL` is set in the environment or in `.env`.
