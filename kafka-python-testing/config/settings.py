"""Configuration settings for kafka-python-testing."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_DATA_DIR = PROJECT_ROOT / "test_data"
TRANSACTIONS_FILE = TEST_DATA_DIR / "transactions.json"
REPORTS_DIR = PROJECT_ROOT / "reports"
JUNIT_XML_PATH = REPORTS_DIR / "pytest_results.xml"
SUMMARY_REPORT_PATH = REPORTS_DIR / "test_summary.md"

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "transactions")
TOPIC_NUM_PARTITIONS = int(os.getenv("TOPIC_NUM_PARTITIONS", "1"))
TOPIC_REPLICATION_FACTOR = int(os.getenv("TOPIC_REPLICATION_FACTOR", "1"))

DEFAULT_CONSUMER_GROUP = os.getenv(
    "KAFKA_CONSUMER_GROUP", "transactions-consumer-group"
)

def _parse_producer_acks(raw_value: str) -> str | int:
    stripped = raw_value.strip()
    if stripped in ("0", "1", "-1"):
        return int(stripped)
    return stripped


PRODUCER_RETRIES = int(os.getenv("KAFKA_PRODUCER_RETRIES", "3"))
PRODUCER_ACKS: str | int = _parse_producer_acks(os.getenv("KAFKA_PRODUCER_ACKS", "all"))
PRODUCER_REQUEST_TIMEOUT_MS = int(os.getenv("KAFKA_PRODUCER_REQUEST_TIMEOUT_MS", "10000"))
PRODUCER_SEND_TIMEOUT_SEC = float(os.getenv("KAFKA_PRODUCER_SEND_TIMEOUT_SEC", "10"))
PRODUCER_RETRY_BACKOFF_MS = int(os.getenv("KAFKA_PRODUCER_RETRY_BACKOFF_MS", "200"))

CONSUMER_TIMEOUT_MS = int(os.getenv("KAFKA_CONSUMER_TIMEOUT_MS", "5000"))
CONSUMER_POLL_TIMEOUT_MS = int(os.getenv("KAFKA_CONSUMER_POLL_TIMEOUT_MS", "1000"))
CONSUMER_MAX_IDLE_POLLS = int(os.getenv("KAFKA_CONSUMER_MAX_IDLE_POLLS", "3"))
CONSUMER_SESSION_TIMEOUT_MS = int(os.getenv("KAFKA_CONSUMER_SESSION_TIMEOUT_MS", "10000"))
CONSUMER_AUTO_OFFSET_RESET = os.getenv("KAFKA_CONSUMER_AUTO_OFFSET_RESET", "earliest")

BROKER_READINESS_TIMEOUT_SEC = float(os.getenv("KAFKA_READINESS_TIMEOUT_SEC", "60"))
BROKER_READINESS_POLL_INTERVAL_SEC = float(
    os.getenv("KAFKA_READINESS_POLL_INTERVAL_SEC", "2")
)

TEST_TIMEOUT_SEC = int(os.getenv("KAFKA_TEST_TIMEOUT_SEC", "30"))

REQUIRED_TRANSACTION_FIELDS = (
    "transaction_id",
    "account_id",
    "transaction_type",
    "amount",
    "currency",
    "status",
)
VALID_TRANSACTION_TYPES = ("CREDIT", "DEBIT")
VALID_STATUSES = ("SUCCESS", "FAILED")
VALID_CURRENCIES = ("USD", "EUR", "GBP")
