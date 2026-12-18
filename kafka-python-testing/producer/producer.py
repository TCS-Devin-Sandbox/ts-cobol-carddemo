"""Kafka transaction producer reading test_data/transactions.json and publishing to Kafka."""

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from kafka import KafkaProducer
from kafka.errors import KafkaError

from config import settings
from utils.kafka_utils import (
    BROKER_UNAVAILABLE_ERRORS,
    create_topic_idempotent,
    json_serializer,
    key_serializer,
    load_transactions_file,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)


class TransactionProducer:
    """Wrapper around KafkaProducer with JSON serialization, retries, and ack verification."""

    def __init__(
        self,
        bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
        topic: str = settings.KAFKA_TOPIC,
        retries: int = settings.PRODUCER_RETRIES,
        acks: str = settings.PRODUCER_ACKS,
        request_timeout_ms: int = settings.PRODUCER_REQUEST_TIMEOUT_MS,
        send_timeout_sec: float = settings.PRODUCER_SEND_TIMEOUT_SEC,
        value_serializer=json_serializer,
    ) -> None:
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic
        self.send_timeout_sec = send_timeout_sec

        try:
            self._producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers,
                key_serializer=key_serializer,
                value_serializer=value_serializer,
                retries=retries,
                retry_backoff_ms=settings.PRODUCER_RETRY_BACKOFF_MS,
                acks=acks,
                request_timeout_ms=request_timeout_ms,
                max_block_ms=request_timeout_ms,
                bootstrap_timeout_ms=min(request_timeout_ms, 5000),
            )
            logger.info("Connected KafkaProducer to %s", bootstrap_servers)
        except BROKER_UNAVAILABLE_ERRORS:
            logger.error(
                "No Kafka brokers available at %s. Verify broker is running.",
                bootstrap_servers,
            )
            raise

    def __enter__(self) -> "TransactionProducer":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def is_connected(self, topic: str | None = None) -> bool:
        """Verify live broker connectivity via cluster metadata and topic partition lookup."""
        target_topic = topic or self.topic
        brokers = self._producer._metadata.brokers()
        partitions = self._producer.partitions_for(target_topic)
        return len(brokers) > 0 and bool(partitions)

    def publish_transaction(
        self,
        transaction: dict[str, Any],
        topic: str | None = None,
        key: str | None = None,
    ) -> dict[str, Any]:
        """Publish a single transaction dict and wait for broker acknowledgement."""
        target_topic = topic or self.topic
        msg_key = key if key is not None else transaction.get("transaction_id")
        future = self._producer.send(target_topic, key=msg_key, value=transaction)
        metadata = future.get(timeout=self.send_timeout_sec)
        ack = {
            "topic": metadata.topic,
            "partition": metadata.partition,
            "offset": metadata.offset,
            "timestamp": metadata.timestamp,
            "key": msg_key,
            "transaction_id": transaction.get("transaction_id"),
        }
        logger.info(
            "Ack received: topic=%s partition=%d offset=%d key=%s",
            ack["topic"],
            ack["partition"],
            ack["offset"],
            ack["key"],
        )
        return ack

    def publish_batch(
        self,
        transactions: list[dict[str, Any]],
        topic: str | None = None,
    ) -> list[dict[str, Any]]:
        """Publish a list of transactions, verify every ack, and flush."""
        target_topic = topic or self.topic
        acks: list[dict[str, Any]] = []
        for txn in transactions:
            acks.append(self.publish_transaction(txn, topic=target_topic))
        self.flush()
        logger.info(
            "Published %d/%d transactions to topic '%s'.",
            len(acks),
            len(transactions),
            target_topic,
        )
        return acks

    def publish_raw(
        self,
        raw_bytes: bytes,
        key: str | None = None,
        topic: str | None = None,
    ) -> dict[str, Any]:
        """Publish raw bytes directly (bypassing JSON serializer) for negative tests."""
        target_topic = topic or self.topic
        raw_producer = KafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            key_serializer=key_serializer,
            value_serializer=lambda v: v,
            retries=settings.PRODUCER_RETRIES,
            acks=settings.PRODUCER_ACKS,
            request_timeout_ms=settings.PRODUCER_REQUEST_TIMEOUT_MS,
            max_block_ms=settings.PRODUCER_REQUEST_TIMEOUT_MS,
        )
        try:
            future = raw_producer.send(target_topic, key=key, value=raw_bytes)
            metadata = future.get(timeout=self.send_timeout_sec)
            raw_producer.flush(timeout=self.send_timeout_sec)
            return {
                "topic": metadata.topic,
                "partition": metadata.partition,
                "offset": metadata.offset,
                "key": key,
            }
        finally:
            raw_producer.close(timeout=5)

    def flush(self) -> None:
        """Flush any buffered messages."""
        self._producer.flush(timeout=self.send_timeout_sec)

    def close(self) -> None:
        """Flush and gracefully close the KafkaProducer."""
        try:
            self._producer.flush(timeout=self.send_timeout_sec)
        except KafkaError as exc:
            logger.warning("Error during producer flush on close: %s", exc)
        finally:
            self._producer.close(timeout=5)
            logger.info("KafkaProducer closed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish test transactions to Kafka.")
    parser.add_argument(
        "--bootstrap-servers",
        default=settings.KAFKA_BOOTSTRAP_SERVERS,
        help="Kafka bootstrap server address.",
    )
    parser.add_argument(
        "--topic",
        default=settings.KAFKA_TOPIC,
        help="Target Kafka topic name.",
    )
    parser.add_argument(
        "--data-file",
        default=str(settings.TRANSACTIONS_FILE),
        help="Path to transactions JSON file.",
    )
    parser.add_argument(
        "--ensure-topic",
        action="store_true",
        default=True,
        help="Create topic idempotently if it does not exist (default: True).",
    )
    args = parser.parse_args()

    dataset = load_transactions_file(args.data_file)
    transactions = dataset.get("transactions", [])
    if not transactions:
        logger.error("No transactions found in %s", args.data_file)
        return 1

    try:
        if args.ensure_topic:
            create_topic_idempotent(
                topic_name=args.topic,
                num_partitions=settings.TOPIC_NUM_PARTITIONS,
                replication_factor=settings.TOPIC_REPLICATION_FACTOR,
                bootstrap_servers=args.bootstrap_servers,
            )

        with TransactionProducer(
            bootstrap_servers=args.bootstrap_servers,
            topic=args.topic,
        ) as producer:
            acks = producer.publish_batch(transactions, topic=args.topic)

        print(
            f"PRODUCER_SUMMARY: published={len(acks)} topic={args.topic} "
            f"offsets={acks[0]['offset']}..{acks[-1]['offset']}"
        )
        return 0
    except BROKER_UNAVAILABLE_ERRORS:
        logger.error("Failed to connect to Kafka broker at %s", args.bootstrap_servers)
        return 2
    except KafkaError as exc:
        logger.error("Kafka error while publishing transactions: %s", exc)
        return 3


if __name__ == "__main__":
    sys.exit(main())
