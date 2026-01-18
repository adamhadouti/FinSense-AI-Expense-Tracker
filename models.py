from typing import List, Dict, Optional
from uuid import uuid4
from neo4j import Driver
from database import get_driver

class TransactionModel:
    @staticmethod
    def create_many(user_id: str, year: int, month: int, items: List[Dict]) -> List[Dict]:
        """
        items: [{"amount": 120, "category":"transport", "description":"..."}]
        """
        driver: Driver = get_driver()

        txs = []
        for it in items:
            txs.append({
                "id": str(uuid4()),
                "user_id": user_id,
                "year": int(year),
                "month": int(month),
                "amount": float(it["amount"]),
                "category": str(it["category"]),
                "description": str(it["description"]),
            })

        query = """
        MERGE (u:User {id: $user_id})
        WITH u
        UNWIND $txs AS tx
        CREATE (t:Transaction {
          id: tx.id,
          user_id: tx.user_id,
          year: tx.year,
          month: tx.month,
          amount: tx.amount,
          category: tx.category,
          description: tx.description,
          created_at: datetime()
        })
        MERGE (u)-[:MADE]->(t)
        RETURN t
        """

        with driver.session() as session:
            recs = session.run(query, user_id=user_id, txs=txs)
            out = []
            for r in recs:
                t = r["t"]
                out.append({
                    "id": t["id"],
                    "user_id": t["user_id"],
                    "year": t["year"],
                    "month": t["month"],
                    "amount": float(t["amount"]),
                    "category": t["category"],
                    "description": t["description"]
                })
            return out

    @staticmethod
    def list_month(user_id: str, year: int, month: int) -> List[Dict]:
        driver: Driver = get_driver()
        query = """
        MATCH (t:Transaction {user_id:$user_id, year:$year, month:$month})
        RETURN t
        ORDER BY t.created_at ASC
        """
        with driver.session() as session:
            recs = session.run(query, user_id=user_id, year=int(year), month=int(month))
            out = []
            for r in recs:
                t = r["t"]
                out.append({
                    "id": t["id"],
                    "user_id": t["user_id"],
                    "year": t["year"],
                    "month": t["month"],
                    "amount": float(t["amount"]),
                    "category": t["category"],
                    "description": t["description"]
                })
            return out

    @staticmethod
    def sum_by_category(user_id: str, year: int, month: int) -> Dict[str, float]:
        driver: Driver = get_driver()
        query = """
        MATCH (t:Transaction {user_id:$user_id, year:$year, month:$month})
        RETURN t.category AS category, sum(t.amount) AS total
        """
        with driver.session() as session:
            recs = session.run(query, user_id=user_id, year=int(year), month=int(month))
            return {r["category"]: float(r["total"]) for r in recs}

    @staticmethod
    def daily_totals(user_id: str, year: int, month: int) -> List[Dict[str, float]]:
        driver: Driver = get_driver()
        query = """
        MATCH (t:Transaction {user_id:$user_id, year:$year, month:$month})
        WITH date(t.created_at) AS d, sum(t.amount) AS total
        RETURN d.day AS day, total
        ORDER BY day ASC
        """
        with driver.session() as session:
            recs = session.run(query, user_id=user_id, year=int(year), month=int(month))
            return [{"day": float(r["day"]), "total": float(r["total"])} for r in recs]


class GoalModel:
    @staticmethod
    def upsert(user_id: str, year: int, month: int, category: str, monthly_limit: float) -> Dict:
        driver: Driver = get_driver()
        key = f"{user_id}:{year}:{month}:{category}"
        query = """
        MERGE (g:Goal {key:$key})
        SET g.user_id=$user_id,
            g.year=$year,
            g.month=$month,
            g.category=$category,
            g.monthly_limit=$monthly_limit,
            g.updated_at=datetime()
        RETURN g
        """
        with driver.session() as session:
            r = session.run(
                query,
                key=key,
                user_id=user_id,
                year=int(year),
                month=int(month),
                category=category,
                monthly_limit=float(monthly_limit)
            ).single()
            g = r["g"]
            return {
                "key": g["key"],
                "user_id": g["user_id"],
                "year": g["year"],
                "month": g["month"],
                "category": g["category"],
                "monthly_limit": float(g["monthly_limit"])
            }

    @staticmethod
    def list_month(user_id: str, year: int, month: int) -> List[Dict]:
        driver: Driver = get_driver()
        query = """
        MATCH (g:Goal {user_id:$user_id, year:$year, month:$month})
        RETURN g
        ORDER BY g.category ASC
        """
        with driver.session() as session:
            recs = session.run(query, user_id=user_id, year=int(year), month=int(month))
            out = []
            for r in recs:
                g = r["g"]
                out.append({
                    "key": g["key"],
                    "user_id": g["user_id"],
                    "year": g["year"],
                    "month": g["month"],
                    "category": g["category"],
                    "monthly_limit": float(g["monthly_limit"])
                })
            return out
