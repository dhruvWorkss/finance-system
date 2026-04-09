from sqlalchemy import case, extract, func
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_role
from app.database import get_db
from app.models import Role, Transaction, TransactionType, User
from app.schemas import CategoryBreakdown, MonthlyTotal, SummaryOut, TransactionOut

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/summary", response_model=SummaryOut)
def summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    income = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(Transaction.type == TransactionType.income).scalar()
    expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(Transaction.type == TransactionType.expense).scalar()
    count = db.query(func.count(Transaction.id)).scalar()
    return SummaryOut(total_income=income, total_expenses=expenses, balance=income - expenses, record_count=count)


@router.get("/by-category", response_model=list[CategoryBreakdown])
def by_category(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.analyst, Role.admin)),
):
    rows = (
        db.query(
            Transaction.category,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count"),
        )
        .group_by(Transaction.category)
        .order_by(func.sum(Transaction.amount).desc())
        .all()
    )
    return [CategoryBreakdown(category=r.category, total=r.total, count=r.count) for r in rows]


@router.get("/monthly", response_model=list[MonthlyTotal])
def monthly(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.analyst, Role.admin)),
):
    rows = (
        db.query(
            func.strftime("%Y-%m", Transaction.date).label("month"),
            func.sum(case((Transaction.type == TransactionType.income, Transaction.amount), else_=0)).label("income"),
            func.sum(case((Transaction.type == TransactionType.expense, Transaction.amount), else_=0)).label("expenses"),
        )
        .group_by("month")
        .order_by("month")
        .all()
    )
    return [MonthlyTotal(month=r.month, income=r.income, expenses=r.expenses, net=r.income - r.expenses) for r in rows]


@router.get("/recent", response_model=list[TransactionOut])
def recent(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Transaction).order_by(Transaction.date.desc()).limit(10).all()
