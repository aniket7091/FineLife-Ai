"""FinLife AI – Life Event Agentic Advisor Backend

FastAPI application that provides APIs for customer data,
transaction analysis, life event detection, product recommendations,
and AI agent interactions.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db, get_db
from seed_data import seed_database
from routers import customers, transactions, events, recommendations, agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and seed data on startup."""
    init_db()

    # Check if data exists, seed if empty
    with get_db() as conn:
        count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    if count == 0:
        seed_database()

        # Run initial event detection for all customers
        from engine.event_detector import detect_and_store_events
        with get_db() as conn:
            cust_ids = conn.execute("SELECT id FROM customers").fetchall()
        for c in cust_ids:
            detect_and_store_events(c[0])

        # Run agent analysis for all to pre-populate traces & recommendations
        from engine.agent import run_agent_analysis
        for c in cust_ids:
            run_agent_analysis(c[0])

        print("✅ Initial analysis complete for all customers")

    yield


app = FastAPI(
    title="FinLife AI",
    description="Life Event Agentic Advisor – SBI HackCulture",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(customers.router)
app.include_router(transactions.router)
app.include_router(events.router)
app.include_router(recommendations.router)
app.include_router(agent.router)


@app.get("/")
def root():
    return {
        "name": "FinLife AI",
        "tagline": "Life Event Agentic Advisor",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}
