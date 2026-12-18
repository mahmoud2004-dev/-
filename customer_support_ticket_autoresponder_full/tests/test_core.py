from app.knowledge import KnowledgeRetriever
from app.classification import classify
from app.generation import grounded_fallback

def test_retriever_finds_payment_policy():
    r = KnowledgeRetriever()
    results = r.search("I paid but payment is still pending", top_k=3)
    assert results
    assert results[0]["id"] == "KB002"

def test_classification_payment():
    category, confidence = classify("I paid but my transaction is pending")
    assert category == "payment"
    assert confidence > 0

def test_fallback_with_no_docs_escalates():
    text = grounded_fallback("Where is my order?", [])
    assert "contact a support agent" in text
