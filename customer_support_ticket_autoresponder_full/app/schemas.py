from pydantic import BaseModel, Field
from typing import Optional, List

class TicketCreate(BaseModel):
    message: str = Field(min_length=3, max_length=5000)
    customer_email: Optional[str] = Field(default=None, max_length=254)

class SourceItem(BaseModel):
    id: str
    title: str
    source: str
    category: str
    content: str
    score: float

class DraftReply(BaseModel):
    suggested_reply: str
    sources: List[SourceItem]
    category: str
    confidence: float
    needs_human_review: bool = True
    generation_mode: str
    warning: Optional[str] = None
