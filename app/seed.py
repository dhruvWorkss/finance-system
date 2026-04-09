"""Populate the database with demo users and transactions."""

from datetime import date

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Role, Transaction, TransactionType, User


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Clear existing data
    db.query(Transaction).delete()
    db.query(User).delete()
    db.commit()

    # Users (password for all: "password123")
    hashed = hash_password("password123")
    admin = User(username="admin", email="admin@example.com", hashed_password=hashed, role=Role.admin)
    analyst = User(username="analyst", email="analyst@example.com", hashed_password=hashed, role=Role.analyst)
    viewer = User(username="viewer", email="viewer@example.com", hashed_password=hashed, role=Role.viewer)
    db.add_all([admin, analyst, viewer])
    db.commit()

    # Transactions
    records = [
        Transaction(user_id=admin.id, amount=5000, type=TransactionType.income, category="salary", date=date(2026, 1, 5), description="January salary"),
        Transaction(user_id=admin.id, amount=5000, type=TransactionType.income, category="salary", date=date(2026, 2, 5), description="February salary"),
        Transaction(user_id=admin.id, amount=5000, type=TransactionType.income, category="salary", date=date(2026, 3, 5), description="March salary"),
        Transaction(user_id=admin.id, amount=1200, type=TransactionType.expense, category="rent", date=date(2026, 1, 1), description="January rent"),
        Transaction(user_id=admin.id, amount=1200, type=TransactionType.expense, category="rent", date=date(2026, 2, 1), description="February rent"),
        Transaction(user_id=admin.id, amount=1200, type=TransactionType.expense, category="rent", date=date(2026, 3, 1), description="March rent"),
        Transaction(user_id=admin.id, amount=350, type=TransactionType.expense, category="groceries", date=date(2026, 1, 10), description="Weekly groceries"),
        Transaction(user_id=admin.id, amount=400, type=TransactionType.expense, category="groceries", date=date(2026, 2, 12), description="Weekly groceries"),
        Transaction(user_id=admin.id, amount=120, type=TransactionType.expense, category="utilities", date=date(2026, 1, 15), description="Electricity bill"),
        Transaction(user_id=admin.id, amount=95, type=TransactionType.expense, category="utilities", date=date(2026, 2, 15), description="Electricity bill"),
        Transaction(user_id=admin.id, amount=800, type=TransactionType.income, category="freelance", date=date(2026, 2, 20), description="Side project"),
        Transaction(user_id=admin.id, amount=200, type=TransactionType.expense, category="entertainment", date=date(2026, 3, 8), description="Concert tickets"),
        Transaction(user_id=admin.id, amount=60, type=TransactionType.expense, category="transport", date=date(2026, 3, 10), description="Monthly bus pass"),
        Transaction(user_id=admin.id, amount=1500, type=TransactionType.income, category="freelance", date=date(2026, 3, 15), description="Consulting gig"),
    ]
    db.add_all(records)
    db.commit()
    db.close()
    print(f"Seeded 3 users and {len(records)} transactions.")


if __name__ == "__main__":
    seed()
