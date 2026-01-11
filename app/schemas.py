from enum import Enum
from typing import Any, Dict, Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone
from pydantic import BaseModel, Field

class EventType(str, Enum):
    user_signup = "user_signup"
    user_login = "user_login"
    page_view = "page_view"
    feature_click = "feature_click"
    add_to_cart = "add_to_cart"
    checkout_started = "checkout_started"
    payment_success = "payment_success"
    payment_failed = "payment_failed"

class EventIn(BaseModel):
    event_type: EventType
    user_id: str = Field(min_length=1)
    timestamp: Optional[datetime] = None
    source: str = Field(default="web")
    metadata: Dict[str, Any] = Field(default_factory=dict)

class EventOut(BaseModel):
    status: str
    event_id: UUID

def build_event(e: EventIn, client_id: str) -> dict:
    """
    Create the final event payload we publish to Kafka.
    - event_id generated server-side
    - timestamp set to now if missing
    - client_id attached from JWT (not trusted from client input)
    """
    event_id = uuid4()
    ts = e.timestamp or datetime.now(timezone.utc)

    return {
        "event_id": str(event_id),
        "event_type": e.event_type.value,
        "user_id": e.user_id,
        "timestamp": ts.isoformat().replace("+00:00", "Z"),
        "source": e.source,
        "client_id": client_id,
        "metadata": e.metadata or {},
    }, event_id
