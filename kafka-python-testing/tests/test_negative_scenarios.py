"""Negative test suite covering TC019 through TC024.

Broker vs Application Responsibility:
- Kafka is a byte-oriented commit log; it does NOT inspect JSON syntax, required business
  fields, numeric domain constraints, or deduplicate keys on a standard non-compacted topic.
- Therefore, malformed JSON, missing fields, invalid amounts, and duplicate transaction IDs
  are accepted and persisted by the broker, and must be caught by application-level parsing
  and validation in TransactionConsumer.
- Broker-level errors (NoBrokersAvailable, UnknownTopicOrPartitionError with
  auto.create.topics.enable=false) are raised directly by the Kafka client/broker.
"""

import pytest
from kafka.errors import KafkaTimeoutError, UnknownTopicOrPartitionError

from config import settings
from consumer.consumer import TransactionConsumer
from producer.producer import TransactionProducer
from utils.kafka_utils import (
    BROKER_UNAVAILABLE_ERRORS,
    generate_unique_topic,
    validate_topic_config,
)


@pytest.mark.timeout(30)
def test_tc019_negative_malformed_json(isolated_topic, unique_group_id, invalid_records):
    """TC019: Malformed JSON is accepted as raw bytes by Kafka broker; consumer catches decode errors safely.

    Expected behavior:
    - Broker: persists raw bytes without error.
    - Consumer: safe_json_deserializer traps JSONDecodeError, records entries in
      malformed_messages, does not crash, and continues processing subsequent messages.
    """
    malformed_samples = invalid_records["malformed_json"]
    assert len(malformed_samples) >= 2

    with TransactionProducer(topic=isolated_topic) as producer:
        for idx, raw_str in enumerate(malformed_samples):
            ack = producer.publish_raw(raw_str.encode("utf-8"), key=f"MALFORMED-{idx}")
            assert ack["topic"] == isolated_topic

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(malformed_samples), overall_timeout_sec=10.0
        )

    assert result.raw_count == len(malformed_samples)
    assert len(result.malformed_messages) == len(malformed_samples)
    assert len(result.valid_messages) == 0
    assert all("Malformed JSON" in m["error"] for m in result.malformed_messages)


@pytest.mark.timeout(30)
def test_tc020_negative_missing_fields(isolated_topic, unique_group_id, invalid_records):
    """TC020: Records missing required fields are accepted by broker and rejected by consumer validation.

    Expected behavior:
    - Broker: persists valid JSON objects regardless of missing schema fields.
    - Consumer: validate_transaction_record flags every record missing required fields
      (transaction_id, account_id, transaction_type, amount, currency, status) in invalid_messages.
    """
    missing_samples = invalid_records["missing_fields"]
    assert len(missing_samples) >= 3

    with TransactionProducer(topic=isolated_topic) as producer:
        for rec in missing_samples:
            producer.publish_transaction(rec)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(missing_samples), overall_timeout_sec=10.0
        )

    assert result.raw_count == len(missing_samples)
    assert len(result.valid_messages) == 0
    assert len(result.invalid_messages) == len(missing_samples)
    for item in result.invalid_messages:
        assert any("Missing or empty required field" in err for err in item["errors"])


@pytest.mark.timeout(30)
def test_tc021_negative_invalid_amounts(isolated_topic, unique_group_id, invalid_records):
    """TC021: Records with negative, zero, non-numeric, or null amounts are rejected at app level.

    Expected behavior:
    - Broker: persists valid JSON payloads.
    - Consumer: validate_transaction_record rejects amounts <= 0, non-numeric strings, and null.
    """
    bad_amount_samples = invalid_records["invalid_amounts"]
    assert len(bad_amount_samples) >= 4

    with TransactionProducer(topic=isolated_topic) as producer:
        for rec in bad_amount_samples:
            producer.publish_transaction(rec)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(bad_amount_samples), overall_timeout_sec=10.0
        )

    assert result.raw_count == len(bad_amount_samples)
    assert len(result.valid_messages) == 0
    assert len(result.invalid_messages) == len(bad_amount_samples)
    for item in result.invalid_messages:
        assert any(
            ("Amount must be" in err or "Missing or empty required field: 'amount'" in err)
            for err in item["errors"]
        )


@pytest.mark.timeout(30)
def test_tc022_negative_duplicate_transaction_ids(
    isolated_topic, unique_group_id, invalid_records
):
    """TC022: Duplicate transaction IDs are both appended by broker; consumer detects duplicate IDs.

    Expected behavior:
    - Broker: appends both records at consecutive offsets (Kafka does not deduplicate keys
      on non-compacted topics).
    - Consumer: receives both records and flags the repeated transaction_id in
      duplicate_transaction_ids for application-level idempotency/deduplication.
    """
    dup_samples = invalid_records["duplicate_ids"]
    assert len(dup_samples) == 2
    assert dup_samples[0]["transaction_id"] == dup_samples[1]["transaction_id"]

    with TransactionProducer(topic=isolated_topic) as producer:
        acks = producer.publish_batch(dup_samples)

    assert len(acks) == 2
    assert acks[0]["offset"] == 0
    assert acks[1]["offset"] == 1

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=2, overall_timeout_sec=10.0)

    assert result.raw_count == 2
    assert len(result.valid_messages) == 2
    assert result.duplicate_transaction_ids == [dup_samples[0]["transaction_id"]]


@pytest.mark.timeout(20)
def test_tc023_negative_bad_broker_config():
    """TC023: Bad broker configuration (invalid port/address) fails fast with broker-unavailable error."""
    with pytest.raises(BROKER_UNAVAILABLE_ERRORS):
        TransactionConsumer(
            topic=settings.KAFKA_TOPIC,
            bootstrap_servers="127.0.0.1:19999",
            group_id="bad-broker-test-group",
            bootstrap_timeout_ms=2000,
        )


@pytest.mark.timeout(20)
def test_tc024_negative_nonexistent_topic():
    """TC024: Publishing or describing a nonexistent topic fails when auto-creation is disabled.

    Expected behavior (with KAFKA_AUTO_CREATE_TOPICS_ENABLE=false):
    - Admin describe_topics raises UnknownTopicOrPartitionError.
    - Producer send to nonexistent topic raises KafkaTimeoutError / UnknownTopicOrPartitionError
      within the configured bounded timeout.
    """
    missing_topic = generate_unique_topic(prefix="nonexistent-topic")

    with pytest.raises(UnknownTopicOrPartitionError):
        validate_topic_config(
            topic_name=missing_topic,
            expected_partitions=1,
            expected_rf=1,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        )

    with TransactionProducer(
        topic=missing_topic,
        request_timeout_ms=3000,
        send_timeout_sec=3.0,
    ) as producer:
        with pytest.raises((UnknownTopicOrPartitionError, KafkaTimeoutError)):
            producer.publish_transaction(
                {
                    "transaction_id": "TXN-NONEXIST-01",
                    "account_id": "ACC-9999",
                    "transaction_type": "DEBIT",
                    "amount": 10.00,
                    "currency": "USD",
                    "status": "SUCCESS",
                }
            )
