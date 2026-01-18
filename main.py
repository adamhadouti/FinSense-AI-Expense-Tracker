from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from schemas import ParagraphIn, GoalCreate
from database import init_constraints, close_driver
from nlp import parse_paragraph
from models import TransactionModel, GoalModel
from advice_engine import generate_ai_advice

load_dotenv()

app = FastAPI(title="FinSense API - Paragraph + Goals + Summary + Advice")

# Streamlit -> FastAPI calls (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_constraints()

@app.on_event("shutdown")
def on_shutdown():
    close_driver()

@app.post("/parse")
def parse_and_save(payload: ParagraphIn):
    items = parse_paragraph(payload.text)
    if not items:
        return {"saved": [], "message": "Aucune dépense détectée dans le texte."}
    saved = TransactionModel.create_many(payload.user_id, payload.year, payload.month, items)
    return {"saved": saved}

@app.get("/transactions/{user_id}/{year}/{month}")
def list_transactions(user_id: str, year: int, month: int):
    return {"transactions": TransactionModel.list_month(user_id, year, month)}

@app.post("/goals")
def create_goal(goal: GoalCreate):
    g = GoalModel.upsert(goal.user_id, goal.year, goal.month, goal.category, goal.monthly_limit)
    return {"goal": g}

@app.get("/goals/{user_id}/{year}/{month}")
def list_goals(user_id: str, year: int, month: int):
    return {"goals": GoalModel.list_month(user_id, year, month)}

@app.get("/summary/{user_id}/{year}/{month}")
def get_summary(user_id: str, year: int, month: int):
    txs = TransactionModel.list_month(user_id, year, month)
    by_cat = TransactionModel.sum_by_category(user_id, year, month)
    daily = TransactionModel.daily_totals(user_id, year, month)
    goals = GoalModel.list_month(user_id, year, month)

    total_spent = sum(t["amount"] for t in txs)

    return {
        "user_id": user_id,
        "year": int(year),
        "month": int(month),
        "total_spent": float(total_spent),
        "nb_transactions": len(txs),
        "by_category": by_cat,
        "daily": daily,
        "goals": goals
    }

@app.get("/advice/{user_id}/{year}/{month}")
def get_advice(user_id: str, year: int, month: int, objective: str = ""):
    summary = get_summary(user_id, year, month)
    advice = generate_ai_advice(summary, objective)
    return {"advice": advice}

@app.get("/health")
def health():
    return {"status": "ok"}

from database import reset_month

@app.delete("/reset/{user_id}/{year}/{month}")
def reset_user_month(user_id: str, year: int, month: int):
    reset_month(user_id, year, month)
    return {
        "status": "ok",
        "message": "Month reset successfully"
    }
