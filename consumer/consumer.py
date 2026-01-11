import os
import json
import time
import psycopg2
from kafka import KafkaConsumer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "events.v1")
KAFKA_GROUP = os.getenv("KAFKA_GROUP", "events-consumer-v1")

PG_HOST = os.getenv("PG_HOST", "pg12")
PG_PORT = int(os.getenv("PG_PORT", "5432"))
PG_DB = os.getenv("PG_DB", "rapid_read")
PG_USER = os.getenv("PG_USER", "kvtm_qa_admin")
PG_PASS = os.getenv("PG_PASS", "7ykrQ39K3PLPa")

def connect_pg():
    return psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASS,
        connect_timeout=5,
    )

def main():
    print(f"[consumer] kafka={KAFKA_BOOTSTRAP} topic={KAFKA_TOPIC} group={KAFKA_GROUP}")
    print(f"[consumer] pg={PG_HOST}:{PG_PORT} db={PG_DB} user={PG_USER}")

    # Connect Postgres
    try:
        conn = connect_pg()
        conn.autocommit = True
        print("[consumer] connected to postgres ✅")
    except Exception as e:
        print("[consumer] FAILED to connect to postgres ❌", e)
        raise

    # Kafka consumer (manual commit -> commit only after DB insert)
    consumer = KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id=KAFKA_GROUP,
        auto_offset_reset="earliest",
        enable_auto_commit=False,  # important
        value_deserializer=lambda b: json.loads(b.decode("utf-8")),
        key_deserializer=lambda b: b.decode("utf-8") if b else None,
        max_poll_records=50,
    )
    print("[consumer] connected to kafka ✅")

    insert_sql = """
    INSERT INTO raw_events (event_id, event_type, user_id, ts, source, client_id, metadata)
    VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
    ON CONFLICT (event_id) DO NOTHING;
    """

    while True:
        try:
            records = consumer.poll(timeout_ms=5000, max_records=50)

            if not records:
                # no messages right now
                continue

            total = sum(len(v) for v in records.values())
            print(f"[consumer] polled {total} message(s)")

            with conn.cursor() as cur:
                for tp, msgs in records.items():
                    for msg in msgs:
                        ev = msg.value

                        required = ["event_id", "event_type", "user_id", "timestamp", "source", "client_id"]
                        if any(k not in ev for k in required):
                            print("[consumer] skip malformed event:", ev)
                            continue

                        cur.execute(
                            insert_sql,
                            (
                                ev["event_id"],
                                ev["event_type"],
                                ev["user_id"],
                                ev["timestamp"],
                                ev["source"],
                                ev["client_id"],
                                json.dumps(ev.get("metadata", {})),
                            ),
                        )
                        print("[consumer] inserted (or existed):", ev["event_id"])

            # commit offsets only after DB writes succeed
            consumer.commit()
            print("[consumer] committed offsets ✅")

        except psycopg2.OperationalError as e:
            print("[consumer] Postgres error, reconnecting in 2s:", e)
            time.sleep(2)
            conn = connect_pg()
            conn.autocommit = True
        except Exception as e:
            print("[consumer] unexpected error:", e)
            time.sleep(1)

if __name__ == "__main__":
    main()
