from fastapi import APIRouter, Depends, HTTPException, status
from kafka.errors import KafkaError

from app.rate_limit import rate_limit
from app.schemas import EventIn, EventOut, build_event
from app.kafka_client import get_producer
from app.config import settings

router = APIRouter(prefix="/events", tags=["events"])

@router.post("", response_model=EventOut, status_code=status.HTTP_202_ACCEPTED)
def ingest_event(e: EventIn, client_id: str = Depends(rate_limit)):
    payload, event_id = build_event(e, client_id=client_id)

    producer = get_producer()
    try:
        # key=user_id keeps per-user ordering if you add partitions later
        future = producer.send(settings.KAFKA_TOPIC, key=payload["user_id"], value=payload)

        # Wait briefly for broker ack (good for correctness in v1)
        future.get(timeout=2)
    except KafkaError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Kafka unavailable. Try again later.",
        )

    return EventOut(status="queued", event_id=event_id)
