"""Kafka transaction consumer with JSON deserialization, field validation, and bounded timeouts."""

import argparse
import logging
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from kafka import KafkaConsumer
from kafka.errors import KafkaError

from config import settings
from utils.kafka_utils import (
    BROKER_UNAVAILABLE_ERRORS,
    generate_unique_group,
    key_deserializer,
    load_transactions_file,
    reconcile_transactions,
    safe_json_deserializer,
    validate_transaction_record,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass
class ConsumeResult:
    """Structured result returned by TransactionConsumer.consume_messages."""

    raw_count: int = 0
    valid_messages: list[dict[str, Any]] = field(default_factory=list)
    invalid_messages: list[dict[str, Any]] = field(default_factory=list)
    malformed_messages: list[dict[str, Any]] = field(default_factory=list)
    duplicate_transaction_ids: list[str] = field(default_factory=list)
    records_metadata: list[dict[str, Any]] = field(default_factory=list)
    timed_out: bool = False
    elapsed_sec: float = 0.0


class TransactionConsumer:
    """Wrapper around KafkaConsumer with safe JSON parsing, validation, and non-hanging polls."""

    def __init__(
        self,
        topic: str = settings.KAFKA_TOPIC,
        bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id: str = settings.DEFAULT_CONSUMER_GROUP,
        auto_offset_reset: str = settings.CONSUMER_AUTO_OFFSET_RESET,
        consumer_timeout_ms: int = settings.CONSUMER_TIMEOUT_MS,
        session_timeout_ms: int = settings.CONSUMER_SESSION_TIMEOUT_MS,
        enable_auto_commit: bool = True,
        bootstrap_timeout_ms: int = 5000,
    ) -> None:
        self.topic = topic
        self.bootstrap_servers = bootstrap_servers
        self.group_id = group_id
        self.consumer_timeout_ms = consumer_timeout_ms

        try:
            self._consumer = KafkaConsumer(
                topic,
                bootstrap_servers=bootstrap_servers,
                group_id=group_id,
                auto_offset_reset=auto_offset_reset,
                consumer_timeout_ms=consumer_timeout_ms,
                session_timeout_ms=session_timeout_ms,
                enable_auto_commit=enable_auto_commit,
                key_deserializer=key_deserializer,
                value_deserializer=lambda v: v,  # raw bytes; parsed safely in consume loop
                bootstrap_timeout_ms=bootstrap_timeout_ms,
                request_timeout_ms=max(session_timeout_ms + 5000, 15000),
            )
            logger.info(
                "Connected KafkaConsumer to %s (topic=%s, group_id=%s)",
                bootstrap_servers,
                topic,
                group_id,
            )
        except BROKER_UNAVAILABLE_ERRORS:
            logger.error(
                "No Kafka brokers available at %s. Verify broker is running.",
                bootstrap_servers,
            )
            raise

    def __enter__(self) -> "TransactionConsumer":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    @property
    def subscription(self) -> set[str]:
        return set(self._consumer.subscription() or set())

    def wait_for_assignment(self, timeout_sec: float = 10.0) -> set[Any]:
        """Poll briefly until partition assignment is received or timeout expires."""
        deadline = time.monotonic() + timeout_sec
        while time.monotonic() < deadline:
            self._consumer.poll(timeout_ms=200)
            assigned = self._consumer.assignment()
            if assigned:
                return set(assigned)
        return set(self._consumer.assignment())

    def consume_messages(
        self,
        max_messages: int | None = None,
        poll_timeout_ms: int = settings.CONSUMER_POLL_TIMEOUT_MS,
        max_idle_polls: int = settings.CONSUMER_MAX_IDLE_POLLS,
        overall_timeout_sec: float | None = None,
    ) -> ConsumeResult:
        """Poll messages with bounded idle polls and overall deadline so consumption never hangs."""
        result = ConsumeResult()
        seen_ids: set[str] = set()
        idle_polls = 0
        start_time = time.monotonic()
        effective_timeout_sec = (
            overall_timeout_sec
            if overall_timeout_sec is not None
            else max(self.consumer_timeout_ms / 1000.0, 0.1)
        )
        deadline = start_time + effective_timeout_sec

        while time.monotonic() < deadline:
            if max_messages is not None and result.raw_count >= max_messages:
                break
            remaining_ms = int(max(1, (deadline - time.monotonic()) * 1000))
            effective_poll_ms = min(poll_timeout_ms, remaining_ms)
            poll_kwargs: dict[str, Any] = {"timeout_ms": effective_poll_ms}
            if max_messages is not None:
                poll_kwargs["max_records"] = max_messages - result.raw_count
            batches = self._consumer.poll(**poll_kwargs)

            if not batches:
                idle_polls += 1
                if idle_polls >= max_idle_polls:
                    result.timed_out = True
                    break
                continue

            idle_polls = 0
            for tp, records in batches.items():
                for msg in records:
                    result.raw_count += 1
                    meta = {
                        "topic": msg.topic,
                        "partition": msg.partition,
                        "offset": msg.offset,
                        "key": msg.key,
                        "timestamp": msg.timestamp,
                    }
                    result.records_metadata.append(meta)

                    parsed, decode_error = safe_json_deserializer(msg.value)
                    if decode_error is not None:
                        logger.warning(
                            "Malformed JSON at topic=%s partition=%d offset=%d: %s",
                            msg.topic,
                            msg.partition,
                            msg.offset,
                            decode_error,
                        )
                        result.malformed_messages.append(
                            {
                                "metadata": meta,
                                "raw_value": msg.value.decode("utf-8", errors="replace")
                                if isinstance(msg.value, (bytes, bytearray))
                                else repr(msg.value),
                                "error": decode_error,
                            }
                        )
                    else:
                        is_valid, validation_errors = validate_transaction_record(parsed)
                        if not is_valid:
                            logger.warning(
                                "Invalid transaction at offset=%d: %s",
                                msg.offset,
                                "; ".join(validation_errors),
                            )
                            result.invalid_messages.append(
                                {
                                    "metadata": meta,
                                    "payload": parsed,
                                    "errors": validation_errors,
                                }
                            )
                        else:
                            txn_id = parsed["transaction_id"]
                            if txn_id in seen_ids:
                                logger.warning(
                                    "Duplicate transaction_id detected at offset=%d: %s",
                                    msg.offset,
                                    txn_id,
                                )
                                result.duplicate_transaction_ids.append(txn_id)
                            else:
                                seen_ids.add(txn_id)
                            result.valid_messages.append(parsed)

                    if max_messages is not None and result.raw_count >= max_messages:
                        result.elapsed_sec = round(time.monotonic() - start_time, 3)
                        return result

        if time.monotonic() >= deadline:
            result.timed_out = True
        result.elapsed_sec = round(time.monotonic() - start_time, 3)
        return result

    def close(self) -> None:
        """Gracefully close the KafkaConsumer."""
        try:
            self._consumer.close(autocommit=True)
            logger.info("KafkaConsumer closed (group_id=%s).", self.group_id)
        except KafkaError as exc:
            logger.warning("Error closing KafkaConsumer: %s", exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Consume test transactions from Kafka.")
    parser.add_argument(
        "--bootstrap-servers",
        default=settings.KAFKA_BOOTSTRAP_SERVERS,
        help="Kafka bootstrap server address.",
    )
    parser.add_argument(
        "--topic",
        default=settings.KAFKA_TOPIC,
        help="Kafka topic to subscribe to.",
    )
    parser.add_argument(
        "--group-id",
        default=None,
        help="Consumer group ID (defaults to a fresh unique group if omitted).",
    )
    parser.add_argument(
        "--max-messages",
        type=int,
        default=None,
        help="Optional maximum number of messages to consume.",
    )
    parser.add_argument(
        "--timeout-sec",
        type=float,
        default=None,
        help="Overall consumption timeout in seconds (defaults to KAFKA_CONSUMER_TIMEOUT_MS / 1000).",
    )
    parser.add_argument(
        "--reconcile-file",
        default=str(settings.TRANSACTIONS_FILE),
        help="Optional transactions JSON file to reconcile consumed payloads against.",
    )
    args = parser.parse_args()

    group_id = args.group_id or generate_unique_group("cli-transactions-consumer")

    try:
        with TransactionConsumer(
            topic=args.topic,
            bootstrap_servers=args.bootstrap_servers,
            group_id=group_id,
        ) as consumer:
            result = consumer.consume_messages(
                max_messages=args.max_messages,
                overall_timeout_sec=args.timeout_sec,
            )

        print(
            f"CONSUMER_SUMMARY: raw={result.raw_count} valid={len(result.valid_messages)} "
            f"invalid={len(result.invalid_messages)} malformed={len(result.malformed_messages)} "
            f"duplicates={len(result.duplicate_transaction_ids)} elapsed_sec={result.elapsed_sec}"
        )

        if args.reconcile_file:
            expected = load_transactions_file(args.reconcile_file).get("transactions", [])
            recon = reconcile_transactions(expected, result.valid_messages)
            reconciled_clean = (
                recon["reconciled"]
                and len(result.invalid_messages) == 0
                and len(result.malformed_messages) == 0
            )
            print(
                f"RECONCILIATION: reconciled={reconciled_clean} "
                f"published={recon['published_count']} consumed={recon['consumed_count']} "
                f"missing={len(recon['missing_ids'])} extra={len(recon['extra_ids'])} "
                f"duplicates={len(recon['unexpected_duplicates'])} "
                f"mismatches={len(recon['payload_mismatches'])} "
                f"invalid={len(result.invalid_messages)} "
                f"malformed={len(result.malformed_messages)} "
                f"published_amount={recon['published_total_amount']} "
                f"consumed_amount={recon['consumed_total_amount']}"
            )
            return 0 if reconciled_clean else 4

        return 0
    except BROKER_UNAVAILABLE_ERRORS:
        logger.error("Failed to connect to Kafka broker at %s", args.bootstrap_servers)
        return 2
    except KafkaError as exc:
        logger.error("Kafka error while consuming transactions: %s", exc)
        return 3


if __name__ == "__main__":
    sys.exit(main())
