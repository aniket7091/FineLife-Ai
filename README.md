# FinLife AI – Life Event Agentic Advisor

> AI-powered SBI banking platform that detects life events from transaction patterns and recommends personalized financial products.

![SBI HackCulture 2025](https://img.shields.io/badge/SBI-HackCulture%202025-blue)
![Python](https://img.shields.io/badge/Python-FastAPI-green)
![React](https://img.shields.io/badge/React-Vite-cyan)
![AI](https://img.shields.io/badge/AI-Agentic-purple)

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+

### 1. Start the Backend

```bash
cd backend
pip3 install -r requirements.txt
python3 -m uvicorn main:app --reload --port 8000
```

The backend will:
- Initialize the SQLite database
- Seed 12 synthetic customers with transaction histories
- Run event detection and AI analysis for all customers
- Start the API server on `http://localhost:8000`

### 2. Start the Streamlit App (Main UI)

```bash
pip install streamlit
streamlit run app.py
```

Streamlit UI runs on `http://localhost:8501`

### 3. Start the Web Frontend (Alternative UI)

```bash
cd frontend1
npm install express
node server.js
```

Web Frontend runs on `http://localhost:3000`

### 4. View Presentation Slides

Open `presentation.html` in any modern web browser to view the interactive Reveal.js slide deck.

## 📊 Demo Scenarios

| Customer | Life Event | Expected Detection | Recommended Product |
|----------|-----------|-------------------|-------------------|
| **Rahul Sharma** | Salary ₹90k → ₹120k | Salary Hike (95%) | SBI SIP |
| **Priya Patel** | Wedding spending cluster | Marriage Planning (92%) | SBI Joint Account |
| **Aman Verma** | Flights + Hotels + Forex | International Travel (90%) | SBI Forex Card |
| Sneha Reddy | Hospital + Baby products | New Baby | SBI Child Plan |
| Vikram Singh | Property + Home Loan | Home Purchase | SBI Home Loan |
| Meera Iyer | FD + Pension + Insurance | Retirement | SBI Senior Citizen FD |

## 🏗️ Architecture

### Tech Stack
- **Frontend**: Streamlit (app.py) & Node.js/Express (frontend1/)
- **Backend**: FastAPI, Python 3.9+, Pydantic
- **Database**: SQLite (file-based, zero config)
- **AI Engine**: Llama 3.3 via Groq API (Agentic pattern detection & reasoning traces)

### Key Features
1. **Agentic AI** – 6-step analysis pipeline with full reasoning traces
2. **Explainable AI** – Transparent confidence scoring and evidence display
3. **Digital Engagement** – Personalized proactive messages for each customer
4. **Life Event Detection** – Pattern matching across 6 event types
5. **Product Recommendations** – Automated SBI product matching

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/customers` | List all customers |
| GET | `/api/customers/{id}` | Customer details |
| GET | `/api/transactions/{id}` | Transaction history |
| GET | `/api/transactions/{id}/monthly` | Monthly aggregation |
| GET | `/api/transactions/{id}/categories` | Category breakdown |
| GET | `/api/events` | All detected events |
| POST | `/api/events/detect/{id}` | Run detection |
| GET | `/api/recommendations` | All recommendations |
| GET | `/api/agent/analyze/{id}` | Full agent analysis |
| GET | `/api/agent/trace/{id}` | Reasoning traces |
| POST | `/api/agent/chat` | Chat with AI agent |
| GET | `/api/agent/dashboard/kpis` | Dashboard KPIs |

## 📱 Pages

1. **Dashboard** – KPIs, charts, event timeline, recommendations
2. **Customer Profile** – Detailed view with transaction table
3. **Event Detection** – Feed of all detected life events
4. **Recommendation Center** – AI-matched product cards
5. **AI Chat Panel** – Conversational Q&A per customer
6. **Agent Trace Viewer** – Step-by-step reasoning visualization

## 🎨 Design

- SBI-inspired dark blue theme
- Glassmorphism cards with backdrop blur
- Gradient accents (Blue → Teal → Gold)
- Micro-animations and transitions
- Fully responsive design
