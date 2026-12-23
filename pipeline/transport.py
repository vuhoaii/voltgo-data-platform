"""Finite replay with MQTT QoS 1, run-scoped Kafka offsets and an end-to-end check."""

import hashlib
import json
import logging
import os
import threading
import time
import uuid
from itertools import islice

TOPIC = "voltgo.meter.v1"
CHANGES = "voltgo.sessions.v1"
LOG = logging.getLogger("voltgo")


def broker():
    return os.getenv("KAFKA_BOOTSTRAP", "127.0.0.1:9092")


def producer():
    from confluent_kafka import Producer

    return Producer(
        {
            "bootstrap.servers": broker(),
            "acks": "all",
            "enable.idempotence": True,
            "linger.ms": 5,
            "delivery.timeout.ms": 60000,
            "allow.auto.create.topics": True,
        }
    )


def send_outbox(conn):
    """At least once. Consumers identify duplicates by change_id."""
    prod = producer()
    count = 0
    while True:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("""SELECT change_id,session_id,row_to_json(t)::text
                FROM csms.session_outbox AS t WHERE delivered_at IS NULL
                ORDER BY change_id LIMIT 500 FOR UPDATE SKIP LOCKED""")
            batch = cur.fetchall()
            if not batch:
                break
            errs = []
            for _, sid, body in batch:
                prod.produce(
                    CHANGES,
                    key=sid,
                    value=body,
                    on_delivery=lambda e, m: errs.append(e) if e else None,
                )
            if prod.flush(75) or errs:
                raise RuntimeError(f"Kafka CDC not acknowledged: {errs[:1]}")
            cur.execute(
                "UPDATE csms.session_outbox SET delivered_at=now() WHERE change_id=ANY(%s)",
                ([r[0] for r in batch],),
            )
            count += len(batch)
    LOG.info("CDC delivered %d session changes", count)
    return count


def relay(source, destination):
    """The broker receives packets of up to 120 readings. Kafka retains each ordered packet."""
    import paho.mqtt.client as mqtt
    from confluent_kafka import Consumer, TopicPartition

    run_id = uuid.uuid4().hex
    mqtt_topic = "voltgo/meter/" + run_id
    prod = producer()
    errors = []
    offsets = []

    # Acknowledged marker lets us seek to this run on partition 0 without relying on consumer history.
    def mark(e, msg):
        if e:
            errors.append(str(e))
        else:
            offsets.append(msg.offset())

    prod.produce(TOPIC, partition=0, key=run_id, value=b"BEGIN", on_delivery=mark)
    if prod.flush(70) or errors or not offsets:
        raise RuntimeError(f"Kafka unavailable: {errors[:1]}")
    reader = Consumer(
        {
            "bootstrap.servers": broker(),
            "group.id": "voltgo-" + run_id,
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    reader.assign([TopicPartition(TOPIC, 0, offsets[0] + 1)])
    bridge = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id="bridge-" + run_id[:12]
    )
    sensor = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id="sensor-" + run_id[:12]
    )
    ready, connected, done = threading.Event(), threading.Event(), threading.Event()
    expected = hashlib.sha256()
    accepted = set()

    def on_message(client, userdata, msg):
        try:
            index, body = msg.payload.split(b"\n", 1)
            if index == b"END":
                done.set()
                return
            if index in accepted:
                return
            prod.produce(
                TOPIC,
                partition=0,
                key=run_id,
                value=body,
                on_delivery=lambda e, m: errors.append(str(e)) if e else None,
            )
            prod.poll(0)
            accepted.add(index)
        except Exception as e:
            errors.append(str(e))
            done.set()

    bridge.on_message = on_message
    bridge.on_connect = lambda c, u, f, rc, p: c.subscribe(mqtt_topic, qos=1)
    bridge.on_subscribe = lambda *args: ready.set()
    sensor.on_connect = lambda *args: connected.set()

    def send(payload):
        info = sensor.publish(mqtt_topic, payload, qos=1)
        info.wait_for_publish(timeout=15)
        if not info.is_published():
            raise TimeoutError("MQTT publish timeout")

    try:
        for client in (bridge, sensor):
            client.connect(
                os.getenv("MQTT_HOST", "127.0.0.1"),
                int(os.getenv("MQTT_PORT", "1883")),
                60,
            )
            client.loop_start()
        if not ready.wait(15) or not connected.wait(15):
            raise TimeoutError("MQTT unavailable")
        count = 0
        with source.open("rb") as f:
            while packet := list(islice(f, 120)):
                body = b"".join(line.rstrip(b"\r\n") + b"\n" for line in packet)
                send(str(count).encode() + b"\n" + body)
                expected.update(body)
                count += len(packet)
        send(b"END\n")
        if not done.wait(60) or prod.flush(70) or errors:
            raise RuntimeError(f"MQTT bridge failed: {errors[:1]}")
        digest = hashlib.sha256()
        deadline = time.monotonic() + 90
        received = 0
        with destination.open("wb") as f:
            while received < count:
                if time.monotonic() > deadline:
                    raise TimeoutError(f"Kafka delivered {received}/{count}")
                for msg in reader.consume(1000, timeout=0.3):
                    if msg.error():
                        raise RuntimeError(msg.error())
                    if msg.key() != run_id.encode():
                        continue
                    line = msg.value()
                    f.write(line)
                    digest.update(line)
                    received += len(line.splitlines())
        if received != count or expected.digest() != digest.digest():
            raise ValueError("Source and Kafka replay differ")
        audit = dict(
            topic=TOPIC,
            partition=0,
            run=run_id,
            start_offset=offsets[0] + 1,
            records=received,
            sha256=digest.hexdigest(),
        )
        destination.with_name("transport.json").write_text(
            json.dumps(audit, indent=2), encoding="utf-8"
        )
        LOG.info("Verified MQTT -> Kafka -> Bronze: %d events", received)
        return audit
    finally:
        for client in (sensor, bridge):
            client.disconnect()
            client.loop_stop()
        reader.close()
