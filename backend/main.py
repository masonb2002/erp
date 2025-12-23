import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

# import engine and session helper
from db import engine

# Import models to register metadata
from models import *  # noqa: F401,F403
from api import router as api_router

app = FastAPI(title="ERP Backend")

# Allow local dev frontend to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)


app.include_router(api_router)


@app.get("/health")
def health():
    return {"status": "ok"}
