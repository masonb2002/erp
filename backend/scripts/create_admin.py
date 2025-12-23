"""Create an admin user and print a test JWT.

Usage:
  python scripts/create_admin.py

Ensure `DATABASE_URL` and `JWT_SECRET` are set in environment or .env
"""
from sqlmodel import Session
import os
from db import engine
import models
from auth import create_jwt

def main():
    name = os.getenv('ADMIN_NAME','admin')
    email = os.getenv('ADMIN_EMAIL','admin@example.com')
    with Session(engine) as session:
        user = models.User(name=name, email=email, is_admin=True)
        session.add(user)
        session.commit()
        session.refresh(user)
        token = create_jwt({'sub': str(user.id), 'name': user.name, 'email': user.email})
        print('Created admin:', user.id, user.email)
        print('Test JWT (use as Authorization: Bearer <token> or cookie erp_token):')
        print(token)

if __name__ == '__main__':
    main()
