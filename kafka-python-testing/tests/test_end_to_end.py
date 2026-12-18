"""End-to-end test suite covering TC013 through TC018."""

import pytest

from consumer.consumer import TransactionConsumer
from producer.producer import TransactionProducer
from utils.kafka_utils import reconcile_transactions


@pytest.mark.timeout(30)
def test_tc013_e2e_single_message(isolated_topic, unique_group_id, valid_transactions):
    """TC013: End-to-end round-trip of a single transaction from producer to consumer."""
    expected = valid_transactions[0]
    with TransactionProducer(topic=isolated_topic) as producer:
        ack = producer.publish_transaction(expected)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=1, overall_timeout_sec=10.0)

    assert ack["offset"] == 0
    assert len(result.valid_messages) == 1
    assert result.valid_messages[0] == expected


@pytest.mark.timeout(30)
def test_tc014_e2e_twenty_messages(isolated_topic, unique_group_id, valid_transactions):
    """TC014: End-to-end publish and consume of all 20 transactions with zero loss."""
    assert len(valid_transactions) == 20
    with TransactionProducer(topic=isolated_topic) as producer:
        acks = producer.publish_batch(valid_transactions)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(max_messages=20, overall_timeout_sec=15.0)

    assert len(acks) == 20
    assert result.raw_count == 20
    assert len(result.valid_messages) == 20
    assert len(result.invalid_messages) == 0
    assert len(result.malformed_messages) == 0


@pytest.mark.timeout(30)
def test_tc015_e2e_transaction_id_consistency(isolated_topic, unique_group_id, valid_transactions):
    """TC015: Verify published transaction IDs match consumed transaction IDs with no missing/extra."""
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_batch(valid_transactions)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(valid_transactions), overall_timeout_sec=15.0
        )

    recon = reconcile_transactions(valid_transactions, result.valid_messages)
    assert recon["missing_ids"] == []
    assert recon["extra_ids"] == []
    assert recon["unexpected_duplicates"] == []
    assert recon["unique_published_ids"] == recon["unique_consumed_ids"] == 20


@pytest.mark.timeout(30)
def test_tc016_e2e_amount_consistency(isolated_topic, unique_group_id, valid_transactions):
    """TC016: Verify per-transaction amounts and aggregate total amount match end-to-end."""
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_batch(valid_transactions)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(valid_transactions), overall_timeout_sec=15.0
        )

    recon = reconcile_transactions(valid_transactions, result.valid_messages)
    assert recon["published_total_amount"] == recon["consumed_total_amount"]

    pub_amounts = {t["transaction_id"]: t["amount"] for t in valid_transactions}
    con_amounts = {t["transaction_id"]: t["amount"] for t in result.valid_messages}
    assert con_amounts == pub_amounts


@pytest.mark.timeout(30)
def test_tc017_e2e_partition_ordering(isolated_topic, unique_group_id, valid_transactions):
    """TC017: Verify message ordering is strictly preserved within a single partition."""
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_batch(valid_transactions)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(valid_transactions), overall_timeout_sec=15.0
        )

    published_order = [t["transaction_id"] for t in valid_transactions]
    consumed_order = [t["transaction_id"] for t in result.valid_messages]
    offsets = [m["offset"] for m in result.records_metadata]

    assert consumed_order == published_order
    assert offsets == list(range(len(valid_transactions)))


@pytest.mark.timeout(30)
def test_tc018_e2e_data_integrity(isolated_topic, unique_group_id, valid_transactions):
    """TC018: Verify full field-by-field data integrity across all 20 transactions."""
    with TransactionProducer(topic=isolated_topic) as producer:
        producer.publish_batch(valid_transactions)

    with TransactionConsumer(topic=isolated_topic, group_id=unique_group_id) as consumer:
        result = consumer.consume_messages(
            max_messages=len(valid_transactions), overall_timeout_sec=15.0
        )

    recon = reconcile_transactions(valid_transactions, result.valid_messages)
    assert recon["reconciled"] is True
    assert recon["payload_mismatches"] == []
    assert result.valid_messages == valid_transactions
