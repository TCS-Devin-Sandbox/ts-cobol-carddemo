"""Shared pytest fixtures for kafka-python-testing."""

import sys
from pathlib import Path
from typing import Any, Generator

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import settings
from utils.kafka_utils import (
    create_topic_idempotent,
    delete_topic_if_exists,
    generate_run_id,
    generate_unique_group,
    generate_unique_topic,
    load_transactions_file,
    wait_for_broker_ready,
)


@pytest.fixture(scope="session")
def run_id() -> str:
    """Unique identifier for the current pytest execution."""
    return generate_run_id()


@pytest.fixture(scope="session", autouse=True)
def kafka_ready() -> dict[str, Any]:
    """Ensure local Kafka broker is reachable and the default transactions topic is valid."""
    wait_for_broker_ready(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        timeout_sec=settings.BROKER_READINESS_TIMEOUT_SEC,
    )
    return create_topic_idempotent(
        topic_name=settings.KAFKA_TOPIC,
        num_partitions=settings.TOPIC_NUM_PARTITIONS,
        replication_factor=settings.TOPIC_REPLICATION_FACTOR,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
    )


@pytest.fixture(scope="session")
def test_dataset() -> dict[str, Any]:
    """Load the full test_data/transactions.json dataset."""
    return load_transactions_file(settings.TRANSACTIONS_FILE)


@pytest.fixture(scope="session")
def valid_transactions(test_dataset: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the 20 valid transaction records."""
    return test_dataset["transactions"]


@pytest.fixture(scope="session")
def invalid_records(test_dataset: dict[str, Any]) -> dict[str, Any]:
    """Return the negative-test invalid records dictionary."""
    return test_dataset["invalid_records"]


@pytest.fixture()
def isolated_topic(run_id: str) -> Generator[str, None, None]:
    """Create a unique single-partition topic for test isolation and delete it afterward."""
    topic = generate_unique_topic(prefix=f"test-txn-{run_id}")
    create_topic_idempotent(
        topic_name=topic,
        num_partitions=1,
        replication_factor=1,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
    )
    yield topic
    delete_topic_if_exists(topic, bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS)


@pytest.fixture()
def unique_group_id(run_id: str) -> str:
    """Return a unique consumer group ID per test."""
    return generate_unique_group(prefix=f"grp-{run_id}")
