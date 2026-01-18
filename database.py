import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "")

_driver = None

def get_driver():
    global _driver
    if _driver is None:
        if not NEO4J_PASSWORD:
            raise RuntimeError("NEO4J_PASSWORD is empty. Set it in .env")
        _driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    return _driver

def close_driver():
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None

def init_constraints():
    """
    Create constraints safely (IF NOT EXISTS).
    """
    driver = get_driver()
    queries = [
        # Unique user
        "CREATE CONSTRAINT user_id_unique IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
        # Unique transaction id
        "CREATE CONSTRAINT tx_id_unique IF NOT EXISTS FOR (t:Transaction) REQUIRE t.id IS UNIQUE",
        # Unique goal key
        "CREATE CONSTRAINT goal_key_unique IF NOT EXISTS FOR (g:Goal) REQUIRE g.key IS UNIQUE",
        # Indexes (optional but useful)
        "CREATE INDEX tx_user_year_month IF NOT EXISTS FOR (t:Transaction) ON (t.user_id, t.year, t.month)",
        "CREATE INDEX goal_user_year_month IF NOT EXISTS FOR (g:Goal) ON (g.user_id, g.year, g.month)",
    ]

    with driver.session() as session:
        for q in queries:
            session.run(q)

def reset_month(user_id: str, year: int, month: int):
    driver = get_driver()
    query = """
    MATCH (u:User {id: $user_id})
    OPTIONAL MATCH (u)-[:MADE]->(t:Transaction {year: $year, month: $month})
    OPTIONAL MATCH (u)-[:HAS_GOAL]->(g:Goal {year: $year, month: $month})
    OPTIONAL MATCH (u)-[:HAS_ADVICE]->(a:Advice {year: $year, month: $month})
    DETACH DELETE t, g, a
    """
    with driver.session() as session:
        session.run(
            query,
            user_id=user_id,
            year=year,
            month=month
        )
