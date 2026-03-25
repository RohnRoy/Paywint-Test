from fastapi import FastAPI,Body, Depends
import schemas
import models
from database import Base, engine, SessionLocal
from sqlalchemy.orm import Session

Base.metadata.create_all(engine)


app = FastAPI()

def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

@app.post("/expenses", response_model=schemas.ExpenseResponse)
async def create_expense(expense: schemas.ExpenseCreate, session: Session = Depends(get_session)):
    db_expense = models.Expense(
        name=expense.name,
        amount=expense.amount,
        category=expense.category
    )
    session.add(db_expense)
    session.commit()
    session.refresh(db_expense)

    return db_expense
    

@app.get("/expenses", response_model=list[schemas.ExpenseResponse])
async def get_expenses(session: Session = Depends(get_session)):
    return session.query(models.Expense).all()


@app.get("/expenses/month/{year}/{month}")
async def get_monthly_expenses(year: int, month: int):
    return {"year": year, "month": month, "expenses": []}

from sqlalchemy import func

@app.get("/totals")
async def get_totals(session: Session = Depends(get_session)):
    total_expense = session.query(func.sum(models.Expense.amount)).scalar() or 0

    total_salary = 50000

    remaining = total_salary - total_expense

    return {
        "total_expense": total_expense,
        "total_salary": total_salary,
        "remaining": remaining
    }
