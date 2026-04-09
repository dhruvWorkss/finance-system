import os

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.database import Base, engine
from app.routers import analytics, transactions, users

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Finance Tracking System", version="1.0.0")

app.include_router(users.router)
app.include_router(users.admin_router)
app.include_router(transactions.router)
app.include_router(analytics.router)

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")


@app.get("/", response_class=FileResponse, include_in_schema=False)
def home():
    return FileResponse(os.path.join(TEMPLATES_DIR, "index.html"))
