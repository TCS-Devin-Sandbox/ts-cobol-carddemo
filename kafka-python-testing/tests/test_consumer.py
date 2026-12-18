"""Consumer test suite covering TC007 through TC012."""

import time

import pytest

from consumer.consumer import TransactionConsumer
from producer.producer import TransactionProducer
from utils.kafka_utils import validate_transaction_record


@pytest.mark.timeout(30)
def test_tc007_consumer_subscription(isolated_topic, unique_group_id):
    """TC007: Verify consumer subscribes to target topic and receives partition assignment."""
    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        assert isolated_topic in consumer.subscription
        assigned = consumer.wait_for_assignment(timeout_sec=10.0)
        assert len(assigned) == 1
        tp = next(iter(assigned))
        assert tp.topic == isolated_topic
        assert tp.partition == 0


@pytest.mark.timeout(30)
def test_tc008_consumer_message_consumption(isolated_topic, unique_group_id, valid_transactions):
    """TC008: Verify consumer consumes published messages from an isolated topic."""
    batch = valid_transactions[:5]
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_batch(batch)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=5, overall_timeout_sec=10.0)

    assert result.raw_count == 5
    assert len(result.valid_messages) == 5
    assert len(result.invalid_messages) == 0
    assert len(result.malformed_messages) == 0


@pytest.mark.timeout(30)
def test_tc009_consumer_json_deserialization(isolated_topic, unique_group_id, valid_transactions):
    """TC009: Verify consumer accurately deserializes JSON payload types (str, float, etc.)."""
    sample = valid_transactions[3]
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_transaction(sample)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=1, overall_timeout_sec=10.0)

    assert len(result.valid_messages) == 1
    msg = result.valid_messages[0]
    assert isinstance(msg, dict)
    assert msg == sample
    assert isinstance(msg["amount"], (int, float))
    assert msg["amount"] == sample["amount"]


@pytest.mark.timeout(30)
def test_tc010_consumer_required_field_validation(
    isolated_topic, unique_group_id, valid_transactions
):
    """TC010: Verify consumer validates all 6 required fields on every consumed transaction."""
    sample = valid_transactions[4]
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_transaction(sample)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=1, overall_timeout_sec=10.0)

    assert len(result.valid_messages) == 1
    is_valid, errors = validate_transaction_record(result.valid_messages[0])
    assert is_valid is True
    assert errors == []


@pytest.mark.timeout(20)
def test_tc011_consumer_empty_topic(isolated_topic, unique_group_id):
    """TC011: Verify consumer handles an empty topic gracefully without hanging."""
    with TransactionConsumer(
        topic=isolated_topic,
        group_id=unique_group_id,
        consumer_timeout_ms=1500,
    ) as consumer:
        result = consumer.consume_messages(
            poll_timeout_ms=500,
            max_idle_polls=2,
            overall_timeout_sec=5.0,
        )

    assert result.raw_count == 0
    assert result.valid_messages == []
    assert result.timed_out is True
    assert result.elapsed_sec < 6.0


@pytest.mark.timeout(20)
def test_tc012_consumer_poll_timeout(isolated_topic, unique_group_id, valid_transactions):
    """TC012: Verify consumer exits within bounded poll timeout after consuming available messages."""
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_transaction(valid_transactions[0])

    start = time.monotonic()
    with TransactionConsumer(
        topic=isolated_topic,
        group_id=unique_group_id,
        consumer_timeout_ms=2000,
    ) as consumer:
        # Request more messages than exist so poll timeout must terminate the loop.
        result = consumer.consume_messages(
            max_messages=10,
            poll_timeout_ms=400,
            max_idle_polls=2,
            overall_timeout_sec=6.0,
        )
    elapsed = time.monotonic() - start

    assert result.raw_count == 1
    assert result.timed_out is True
    assert elapsed < 8.0
