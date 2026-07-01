"""Pydantic models and schemas for FinLife AI."""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ── Customer Schemas ──────────────────────────────────────────────

class CustomerBase(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    account_number: str
    account_type: str = "Savings"
    branch: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = None
    occupation: Optional[str] = None
    monthly_income: Optional[float] = None
    avatar_color: Optional[str] = None


class CustomerResponse(CustomerBase):
    id: int
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class CustomerSummary(CustomerResponse):
    total_transactions: int = 0
    total_credits: float = 0
    total_debits: float = 0
    current_balance: float = 0
    events_detected: int = 0
    recommendations_count: int = 0


# ── Transaction Schemas ───────────────────────────────────────────

class TransactionBase(BaseModel):
    customer_id: int
    date: str
    description: str
    category: str
    amount: float
    type: str
    balance_after: Optional[float] = None
    merchant: Optional[str] = None


class TransactionResponse(TransactionBase):
    id: int
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


# ── Event Schemas ─────────────────────────────────────────────────

class DetectedEventBase(BaseModel):
    customer_id: int
    event_type: str
    confidence: float
    detected_at: str
    description: Optional[str] = None
    evidence: Optional[str] = None
    status: str = "new"


class DetectedEventResponse(DetectedEventBase):
    id: int
    customer_name: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


# ── Recommendation Schemas ────────────────────────────────────────

class RecommendationBase(BaseModel):
    customer_id: int
    event_id: Optional[int] = None
    product_name: str
    product_type: str
    message: Optional[str] = None
    personalized_params: Optional[str] = None
    priority: str = "medium"
    status: str = "pending"


class RecommendationResponse(RecommendationBase):
    id: int
    customer_name: Optional[str] = None
    event_type: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


# ── Agent Trace Schemas ───────────────────────────────────────────

class AgentTraceStep(BaseModel):
    step_number: int
    step_name: str
    step_type: str
    input_data: Optional[str] = None
    output_data: Optional[str] = None
    reasoning: Optional[str] = None
    duration_ms: Optional[int] = None
    timestamp: str


class AgentTraceResponse(BaseModel):
    customer_id: int
    customer_name: Optional[str] = None
    steps: List[AgentTraceStep] = []
    total_duration_ms: int = 0


# ── Agent Output Schema ──────────────────────────────────────────

class AgentOutput(BaseModel):
    event: str
    confidence: float
    product: str
    message: str
    reasoning: List[str]


# ── Chat Schemas ──────────────────────────────────────────────────

class AgentRunRequest(BaseModel):
    customer_id: int


class ChatRequest(BaseModel):
    customer_id: int
    message: str


class ChatResponse(BaseModel):
    response: str
    agent_output: Optional[AgentOutput] = None


# ── Dashboard Schemas ─────────────────────────────────────────────

class KPIData(BaseModel):
    total_customers: int
    events_detected: int
    recommendations_sent: int
    engagement_rate: float


class MonthlySpending(BaseModel):
    month: str
    amount: float


class CategorySpending(BaseModel):
    category: str
    amount: float
    percentage: float


class IncomeVsExpense(BaseModel):
    month: str
    income: float
    expense: float
