from typing import Tuple
KEYWORDS = {
    "payment": ["payment", "paid", "charged", "transaction", "pending"],
    "shipping": ["shipping", "delivery", "tracking", "shipped", "parcel"],
    "returns": ["return", "exchange", "eligible", "unused item"],
    "refunds": ["refund", "money back", "reimbursement"],
    "account": ["password", "login", "sign in", "account", "email address"],
    "orders": ["order", "change order", "modify"],
    "cancellation": ["cancel", "cancellation"],
    "technical": ["error", "checkout", "website", "crash", "page"]
}

def classify(message: str) -> Tuple[str, float]:
    text = message.lower()
    scores = {category: sum(1 for word in words if word in text) for category, words in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "general", 0.0
    confidence = min(0.95, 0.5 + 0.15 * scores[best])
    return best, confidence
