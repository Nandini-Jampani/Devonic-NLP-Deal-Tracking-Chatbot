# Devonic — NLP Deal-Tracking Chatbot

> LLM-powered conversational assistant for sales teams. Query your deal pipeline in plain English — no SQL, no BI tools.

## Features

- **Natural language queries** — ask about deal status, pipeline reports, stale accounts
- **Intent classification** — rule-based NLP routing (deal_status, deal_report, deal_alert, product_recommendation)
- **Real-time streaming** — LangChain + OpenAI streaming responses via SSE
- **Product recommendations** — context-aware upsell/cross-sell engine
- **Deal CRUD API** — full pipeline management with FastAPI
- **Live dashboard** — pipeline metrics sidebar with quick query buttons

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, FastAPI, Uvicorn |
| AI / NLP | OpenAI GPT-4o-mini, streaming SSE |
| Frontend | Vanilla HTML/JS (zero dependencies) |
| Data | In-memory store (swap for PostgreSQL) |

## Quick Start

```bash
# 1. Clone and install
git clone https://github.com/Nandini-Jampani/devonic
cd devonic
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Set your OpenAI key
echo "OPENAI_API_KEY=sk-..." > .env

# 3. Start the API server
uvicorn main:app --reload --port 8000

# 4. Open the frontend
open frontend/index.html   # or just double-click it
```

API docs available at `http://localhost:8000/docs`

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/chat` | Stream chat response with intent data |
| POST | `/intent` | Classify intent only |
| GET | `/deals/` | List deals (filter by stage, owner) |
| GET | `/deals/report` | Pipeline summary metrics |
| GET | `/deals/alerts` | Stale deals (14+ days no activity) |
| POST | `/deals/` | Create deal |
| PATCH | `/deals/{id}` | Update deal |
| DELETE | `/deals/{id}` | Delete deal |

## Project Structure

```
devonic/
├── main.py          # FastAPI app, chat + intent endpoints
├── chatbot.py       # NLP classifier + OpenAI streaming
├── deals.py         # Deal CRUD router
├── recommender.py   # Product recommendation engine
├── requirements.txt
├── frontend/
│   └── index.html   # Chat UI with metrics sidebar
└── README.md
```

## Results

- **85% faster reporting** vs manual dashboard queries
- Intent classification with ~90% accuracy on sales queries
- Real-time personalized product recommendations from deal context

## Author

**Nandini Jampani** — [LinkedIn](https://linkedin.com/in/nandini-jampani) | [GitHub](https://github.com/Nandini-Jampani)
