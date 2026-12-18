import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.config import APP_NAME, ROOT_DIR
from app.schemas import TicketCreate
from app.knowledge import KnowledgeRetriever
from app.classification import classify
from app.generation import generate_reply
from app.db import init_db, save_ticket, list_tickets, update_status

retriever = KnowledgeRetriever()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title=APP_NAME, version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(ROOT_DIR / "app" / "static")), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT_DIR / "app" / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/health")
def health():
    return {"status": "ok", "knowledge_documents": len(retriever.documents)}

@app.get("/api/knowledge")
def knowledge():
    return [{"id":d["id"],"title":d["title"],"category":d["category"],"source":d["source"]} for d in retriever.documents]

@app.post("/api/tickets")
def create_ticket(ticket: TicketCreate):
    category, confidence = classify(ticket.message)
    docs = retriever.search(ticket.message, top_k=3)
    reply, mode, warning = generate_reply(ticket.message, docs)
    needs_review = True
    saved_id = save_ticket(
        ticket.message, ticket.customer_email, category, confidence, reply,
        json.dumps([{"id":d["id"],"title":d["title"],"source":d["source"],"score":d["score"]} for d in docs]),
        mode
    )
    return {
        "id": saved_id,
        "message": ticket.message,
        "category": category,
        "confidence": confidence,
        "suggested_reply": reply,
        "sources": docs,
        "needs_human_review": needs_review,
        "generation_mode": mode,
        "warning": warning,
        "status": "pending_review"
    }

@app.get("/api/tickets")
def get_tickets():
    return list_tickets()

@app.patch("/api/tickets/{ticket_id}/status")
def set_ticket_status(ticket_id: int, payload: dict):
    status = payload.get("status")
    allowed = {"pending_review", "approved", "escalated", "closed"}
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {sorted(allowed)}")
    if not update_status(ticket_id, status):
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"id": ticket_id, "status": status}

@app.post("/api/search")
def search(payload: dict):
    query = str(payload.get("query", "")).strip()
    if len(query) < 2:
        raise HTTPException(status_code=400, detail="Query must contain at least 2 characters")
    return {"results": retriever.search(query, top_k=int(payload.get("top_k", 3)))}
