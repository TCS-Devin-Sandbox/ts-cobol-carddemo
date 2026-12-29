"""Producer test suite covering TC001 through TC006."""

import pytest

from config import settings
from consumer.consumer import TransactionConsumer
from producer.producer import TransactionProducer
from utils.kafka_utils import BROKER_UNAVAILABLE_ERRORS, json_deserializer, json_serializer


@pytest.mark.timeout(30)
def test_tc001_producer_connection():
    """TC001: Verify TransactionProducer connects cleanly to the local Kafka broker."""
    with TransactionProducer(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        topic=settings.KAFKA_TOPIC,
    ) as producer:
        assert producer.is_connected() is True
        assert 0 in producer._producer.partitions_for(settings.KAFKA_TOPIC)


@pytest.mark.timeout(30)
def test_tc002_producer_publish_single_message(isolated_topic, valid_transactions):
    """TC002: Verify producer publishes a single transaction and receives broker ack."""
    sample = valid_transactions[0]
    with TransactionProducer(topic=isolated_topic) as producer:
        ack = producer.publish_transaction(sample)

    assert ack["topic"] == isolated_topic
    assert ack["partition"] == 0
    assert ack["offset"] == 0
    assert ack["transaction_id"] == sample["transaction_id"]


@pytest.mark.timeout(30)
def test_tc003_producer_json_serialization(isolated_topic, valid_transactions):
    """TC003: Verify JSON serializer encodes transaction dict accurately and round-trips cleanly."""
    sample = valid_transactions[1]
    raw_bytes = json_serializer(sample)
    assert isinstance(raw_bytes, bytes)
    assert json_deserializer(raw_bytes) == sample

    with TransactionProducer(topic=isolated_topic) as producer:
        ack = producer.publish_transaction(sample)
    assert ack["offset"] == 0


@pytest.mark.timeout(30)
def test_tc004_producer_message_key(isolated_topic, unique_group_id, valid_transactions):
    """TC004: Verify producer attaches transaction_id as the UTF-8 Kafka message key."""
    sample = valid_transactions[2]
    with TransactionProducer(topic=isolated_topic) as producer:
        ack = producer.publish_transaction(sample)

    assert ack["key"] == sample["transaction_id"]

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=1, overall_timeout_sec=10.0)

    assert result.raw_count == 1
    assert result.records_metadata[0]["key"] == sample["transaction_id"]


@pytest.mark.timeout(30)
def test_tc005_producer_multi_publish(isolated_topic, valid_transactions):
    """TC005: Verify producer publishes all 20 transactions with sequential acks and flush."""
    assert len(valid_transactions) >= 20
    with TransactionProducer(topic=isolated_topic) as producer:
        acks = producer.publish_batch(valid_transactions)

    assert len(acks) == len(valid_transactions)
    offsets = [a["offset"] for a in acks]
    assert offsets == list(range(len(valid_transactions)))
    assert all(a["topic"] == isolated_topic and a["partition"] == 0 for a in acks)


@pytest.mark.timeout(20)
def test_tc006_producer_broker_unavailable():
    """TC006: Verify producer raises broker-unavailable error promptly when broker is unreachable."""
    with pytest.raises(BROKER_UNAVAILABLE_ERRORS):
        TransactionProducer(
            bootstrap_servers="127.0.0.1:19092",
            request_timeout_ms=2000,
        )
