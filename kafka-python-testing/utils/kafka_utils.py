"""Reusable Kafka utilities for topic management, serialization, validation, and reconciliation."""

import json
import logging
import math
import time
import uuid
from pathlib import Path
from typing import Any

from kafka import errors as kafka_errors
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import (
    KafkaConnectionError,
    KafkaError,
    KafkaTimeoutError,
    TopicAlreadyExistsError,
    UnknownTopicOrPartitionError,
)

# Compatibility across kafka-python 2.x (NoBrokersAvailable) and 3.x (KafkaTimeoutError / KafkaConnectionError)
NoBrokersAvailable = getattr(kafka_errors, "NoBrokersAvailable", KafkaTimeoutError)
BROKER_UNAVAILABLE_ERRORS = tuple(
    dict.fromkeys((NoBrokersAvailable, KafkaTimeoutError, KafkaConnectionError))
)

from config import settings

logger = logging.getLogger(__name__)


def json_serializer(value: Any) -> bytes:
    """Serialize a Python object to UTF-8 JSON bytes."""
    return json.dumps(value).encode("utf-8")


def json_deserializer(raw_bytes: bytes) -> Any:
    """Deserialize UTF-8 JSON bytes to a Python object."""
    if raw_bytes is None:
        return None
    return json.loads(raw_bytes.decode("utf-8"))


def safe_json_deserializer(raw_bytes: bytes | None) -> tuple[Any | None, str | None]:
    """Safely deserialize UTF-8 JSON bytes, returning (data, error_message)."""
    if raw_bytes is None:
        return None, "Payload is None"
    try:
        decoded = raw_bytes.decode("utf-8")
        return json.loads(decoded), None
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"Malformed JSON payload: {exc}"


def key_serializer(key: str | None) -> bytes | None:
    """Serialize a string message key to UTF-8 bytes."""
    if key is None:
        return None
    return str(key).encode("utf-8")


def key_deserializer(raw_bytes: bytes | None) -> str | None:
    """Deserialize UTF-8 bytes message key to a string."""
    if raw_bytes is None:
        return None
    return raw_bytes.decode("utf-8")


def generate_run_id() -> str:
    """Generate a short unique run identifier for test isolation."""
    return f"{int(time.time())}-{uuid.uuid4().hex[:8]}"


def generate_unique_topic(prefix: str = "test-transactions") -> str:
    """Generate a unique Kafka topic name for isolated test execution."""
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def generate_unique_group(prefix: str = "test-group") -> str:
    """Generate a unique Kafka consumer group ID for isolated test execution."""
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def wait_for_broker_ready(
    bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
    timeout_sec: float = settings.BROKER_READINESS_TIMEOUT_SEC,
    poll_interval_sec: float = settings.BROKER_READINESS_POLL_INTERVAL_SEC,
) -> bool:
    """Poll the Kafka broker until KafkaAdminClient can list topics or timeout expires."""
    deadline = time.monotonic() + timeout_sec
    last_error: Exception | None = None

    while time.monotonic() < deadline:
        admin = None
        try:
            admin = KafkaAdminClient(
                bootstrap_servers=bootstrap_servers,
                request_timeout_ms=5000,
                bootstrap_timeout_ms=5000,
            )
            admin.list_topics()
            logger.info("Kafka broker at %s is ready.", bootstrap_servers)
            return True
        except (*BROKER_UNAVAILABLE_ERRORS, KafkaError, OSError) as exc:
            last_error = exc
            logger.debug("Waiting for Kafka broker at %s: %s", bootstrap_servers, exc)
            time.sleep(poll_interval_sec)
        finally:
            if admin is not None:
                try:
                    admin.close()
                except Exception:
                    pass

    raise TimeoutError(
        f"Kafka broker at {bootstrap_servers} did not become ready within {timeout_sec}s "
        f"(last error: {last_error})"
    )


def list_broker_topics(
    bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
) -> list[str]:
    """Return sorted list of topic names from the broker."""
    admin = KafkaAdminClient(
        bootstrap_servers=bootstrap_servers,
        request_timeout_ms=10000,
    )
    try:
        return sorted(admin.list_topics())
    finally:
        admin.close()


def create_topic_idempotent(
    topic_name: str = settings.KAFKA_TOPIC,
    num_partitions: int = settings.TOPIC_NUM_PARTITIONS,
    replication_factor: int = settings.TOPIC_REPLICATION_FACTOR,
    bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
    wait_timeout_sec: float = 15.0,
) -> dict[str, Any]:
    """Create a Kafka topic idempotently and return its verified metadata."""
    admin = KafkaAdminClient(
        bootstrap_servers=bootstrap_servers,
        request_timeout_ms=10000,
    )
    created = False
    try:
        existing = admin.list_topics()
        if topic_name not in existing:
            new_topic = NewTopic(
                name=topic_name,
                num_partitions=num_partitions,
                replication_factor=replication_factor,
            )
            try:
                admin.create_topics(new_topics=[new_topic], validate_only=False)
                created = True
                logger.info(
                    "Created topic '%s' (partitions=%d, rf=%d).",
                    topic_name,
                    num_partitions,
                    replication_factor,
                )
            except TopicAlreadyExistsError:
                logger.info("Topic '%s' already exists.", topic_name)
        else:
            logger.info("Topic '%s' already exists.", topic_name)

        deadline = time.monotonic() + wait_timeout_sec
        while time.monotonic() < deadline:
            if topic_name in admin.list_topics():
                break
            time.sleep(0.25)
    finally:
        admin.close()

    info = validate_topic_config(
        topic_name=topic_name,
        expected_partitions=num_partitions,
        expected_rf=replication_factor,
        bootstrap_servers=bootstrap_servers,
    )
    info["created"] = created
    return info


def validate_topic_config(
    topic_name: str = settings.KAFKA_TOPIC,
    expected_partitions: int = settings.TOPIC_NUM_PARTITIONS,
    expected_rf: int = settings.TOPIC_REPLICATION_FACTOR,
    bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
) -> dict[str, Any]:
    """Verify topic exists and matches expected partition count and replication factor."""
    admin = KafkaAdminClient(
        bootstrap_servers=bootstrap_servers,
        request_timeout_ms=10000,
    )
    try:
        descriptions = admin.describe_topics([topic_name])
        if not descriptions:
            raise ValueError(f"Topic '{topic_name}' was not returned by describe_topics.")

        topic_meta = descriptions[0]
        error_code = topic_meta.get("error_code", 0)
        if error_code != 0:
            raise UnknownTopicOrPartitionError(
                f"Topic '{topic_name}' describe error_code={error_code}"
            )

        partitions = topic_meta.get("partitions", [])
        actual_partitions = len(partitions)
        actual_rfs = sorted(
            {len(p.get("replica_nodes", p.get("replicas", []))) for p in partitions}
        )
        actual_rf = actual_rfs[0] if len(actual_rfs) == 1 else actual_rfs

        valid = (
            actual_partitions == expected_partitions
            and actual_rf == expected_rf
        )
        result = {
            "topic": topic_name,
            "exists": True,
            "partitions": actual_partitions,
            "replication_factor": actual_rf,
            "expected_partitions": expected_partitions,
            "expected_replication_factor": expected_rf,
            "valid": valid,
        }
        if not valid:
            raise ValueError(
                f"Topic '{topic_name}' config mismatch: expected partitions={expected_partitions}, "
                f"rf={expected_rf}; got partitions={actual_partitions}, rf={actual_rf}"
            )
        return result
    finally:
        admin.close()


def delete_topic_if_exists(
    topic_name: str,
    bootstrap_servers: str = settings.KAFKA_BOOTSTRAP_SERVERS,
) -> bool:
    """Delete a Kafka topic if it exists. Returns True if deleted."""
    admin = KafkaAdminClient(
        bootstrap_servers=bootstrap_servers,
        request_timeout_ms=10000,
    )
    try:
        if topic_name in admin.list_topics():
            admin.delete_topics([topic_name])
            return True
        return False
    except UnknownTopicOrPartitionError:
        return False
    finally:
        admin.close()


def validate_transaction_record(record: Any) -> tuple[bool, list[str]]:
    """Validate a decoded transaction dict against application-level rules.

    Broker vs application responsibility:
    - Kafka broker accepts any byte payload (including malformed JSON, missing fields,
      negative amounts, or duplicate keys).
    - Application-level validation enforces schema completeness and domain constraints.
    """
    errors: list[str] = []
    if not isinstance(record, dict):
        return False, [f"Record must be a JSON object, got {type(record).__name__}"]

    for field in settings.REQUIRED_TRANSACTION_FIELDS:
        if field not in record or record[field] is None or record[field] == "":
            errors.append(f"Missing or empty required field: '{field}'")

    for id_field in ("transaction_id", "account_id"):
        val = record.get(id_field)
        if val is not None and val != "":
            if not isinstance(val, str) or not val.strip():
                errors.append(
                    f"Field '{id_field}' must be a non-empty string, got {type(val).__name__}"
                )

    txn_type = record.get("transaction_type")
    if txn_type is not None and txn_type != "" and txn_type not in settings.VALID_TRANSACTION_TYPES:
        errors.append(
            f"Invalid transaction_type '{txn_type}' (expected one of {settings.VALID_TRANSACTION_TYPES})"
        )

    status = record.get("status")
    if status is not None and status != "" and status not in settings.VALID_STATUSES:
        errors.append(
            f"Invalid status '{status}' (expected one of {settings.VALID_STATUSES})"
        )

    currency = record.get("currency")
    if currency is not None and currency != "" and currency not in settings.VALID_CURRENCIES:
        errors.append(
            f"Invalid currency '{currency}' (expected one of {settings.VALID_CURRENCIES})"
        )

    amount = record.get("amount")
    if "amount" in record and amount is not None and amount != "":
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            errors.append(f"Amount must be numeric, got {type(amount).__name__}: {amount!r}")
        elif not math.isfinite(amount):
            errors.append(f"Amount must be finite, got {amount}")
        elif amount <= 0:
            errors.append(f"Amount must be positive (> 0), got {amount}")

    return len(errors) == 0, errors


def load_transactions_file(
    file_path: Path | str = settings.TRANSACTIONS_FILE,
) -> dict[str, Any]:
    """Load the test dataset JSON file containing valid transactions and invalid records."""
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def reconcile_transactions(
    published: list[dict[str, Any]],
    consumed: list[dict[str, Any]],
) -> dict[str, Any]:
    """Reconcile published transactions against consumed transactions.

    Compares transaction IDs, identifies missing messages, unexpected duplicates,
    and field-level payload mismatches.
    """
    published_by_id: dict[str, dict[str, Any]] = {}
    published_duplicates: list[str] = []
    for rec in published:
        txn_id = rec["transaction_id"]
        if txn_id in published_by_id:
            published_duplicates.append(txn_id)
        published_by_id[txn_id] = rec

    consumed_by_id: dict[str, dict[str, Any]] = {}
    consumed_duplicates: list[str] = []
    for rec in consumed:
        txn_id = rec["transaction_id"]
        if txn_id in consumed_by_id:
            consumed_duplicates.append(txn_id)
        else:
            consumed_by_id[txn_id] = rec

    published_ids = set(published_by_id.keys())
    consumed_ids = set(consumed_by_id.keys())

    missing_ids = sorted(published_ids - consumed_ids)
    extra_ids = sorted(consumed_ids - published_ids)

    payload_mismatches: list[dict[str, Any]] = []
    for txn_id in sorted(published_ids & consumed_ids):
        if published_by_id[txn_id] != consumed_by_id[txn_id]:
            payload_mismatches.append(
                {
                    "transaction_id": txn_id,
                    "published": published_by_id[txn_id],
                    "consumed": consumed_by_id[txn_id],
                }
            )

    published_total_amount = round(sum(float(r["amount"]) for r in published), 2)
    consumed_total_amount = round(sum(float(r["amount"]) for r in consumed), 2)

    reconciled = (
        len(missing_ids) == 0
        and len(extra_ids) == 0
        and len(consumed_duplicates) == 0
        and len(payload_mismatches) == 0
        and len(published) == len(consumed)
        and published_total_amount == consumed_total_amount
    )

    return {
        "published_count": len(published),
        "consumed_count": len(consumed),
        "unique_published_ids": len(published_ids),
        "unique_consumed_ids": len(consumed_ids),
        "missing_ids": missing_ids,
        "extra_ids": extra_ids,
        "published_duplicates": published_duplicates,
        "unexpected_duplicates": consumed_duplicates,
        "payload_mismatches": payload_mismatches,
        "published_total_amount": published_total_amount,
        "consumed_total_amount": consumed_total_amount,
        "reconciled": reconciled,
    }
