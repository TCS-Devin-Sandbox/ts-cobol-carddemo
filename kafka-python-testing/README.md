# kafka-python-testing

Standalone end-to-end Apache Kafka local testing solution using Docker Compose (KRaft mode, `apache/kafka:4.4.0`), Python 3.11, `kafka-python`, and `pytest`.

## Architecture

```
test_data/transactions.json
        │
        ▼
producer/producer.py ──(JSON + transaction_id key)──► Apache Kafka 4.4.0 (KRaft)
                                                      container: kafka-python-testing-broker
                                                      host: localhost:9092 | internal: kafka:29092
                                                      topic: transactions (1 partition, RF=1)
                                                               │
                                                               ▼
consumer/consumer.py ◄──(safe JSON decode + field validation + reconciliation)
        │
        ▼
tests/ (TC001–TC024 via pytest + pytest-timeout) ──► reports/pytest_results.xml
                                                 ──► reports/test_summary.md
```

### Project Structure

```
kafka-python-testing/
  docker-compose.yml               # Single-node Kafka 4.4.0 KRaft broker + healthcheck + named volume
  requirements.txt                 # Pinned Python dependencies
  README.md                        # Setup, execution, and troubleshooting guide
  config/settings.py               # Config-driven broker, topic, timeout, retry, and path settings
  producer/producer.py             # TransactionProducer + CLI publisher with ack verification
  consumer/consumer.py             # TransactionConsumer + CLI consumer with validation & reconciliation
  utils/kafka_utils.py             # Readiness checks, idempotent topic admin, serializers, reconciliation
  test_data/transactions.json      # 20 valid transactions + invalid/malformed/duplicate test records
  tests/conftest.py                # Session broker check + per-test isolated topics & consumer groups
  tests/test_producer.py           # TC001–TC006 (connection, publish, JSON, keys, multi-publish, outage)
  tests/test_consumer.py           # TC007–TC012 (subscribe, consume, deserialize, validate, empty, timeout)
  tests/test_end_to_end.py         # TC013–TC018 (single, 20-batch, IDs, amounts, ordering, integrity)
  tests/test_negative_scenarios.py # TC019–TC024 (malformed JSON, missing fields, bad amounts, dups, bad broker, missing topic)
  reports/test_summary.md          # Human-readable execution & reconciliation report
  reports/pytest_results.xml       # JUnit XML report from pytest
```

## Prerequisites (Verified on Ubuntu 22.04.5 LTS)

- Docker Engine (`29.10.0` verified)
- Docker Compose plugin (`v5.8.0` verified)
- Python `3.11` (`3.11.18` verified) and `pip`

## Quick Start (Ubuntu / Linux)

All commands below assume your working directory is `kafka-python-testing/`.

### 1. Start Local Kafka Broker (KRaft Mode)

```bash
cd kafka-python-testing
docker compose up -d --wait
docker compose ps
```

Stop or restart Kafka:

```bash
docker compose restart
docker compose down          # Stops container, preserves kafka_python_testing_data volume
```

### 2. Set Up Python 3.11 Environment and Install Dependencies

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Create and Validate the `transactions` Topic

```bash
python -c "from utils.kafka_utils import wait_for_broker_ready, create_topic_idempotent; wait_for_broker_ready(); print(create_topic_idempotent('transactions', 1, 1))"
```

Verify topic metadata directly on the broker:

```bash
docker exec kafka-python-testing-broker /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --describe --topic transactions
```

### 4. Run the Producer

Publishes all 20 transactions from `test_data/transactions.json` with `transaction_id` as message key and confirms every broker ack:

```bash
python producer/producer.py
```

### 5. Run the Consumer (with Reconciliation)

Consumes from `transactions` using a fresh consumer group and reconciles consumed payloads against `test_data/transactions.json`:

```bash
python consumer/consumer.py --max-messages 20
```

### 6. Run the Full Pytest Suite (TC001–TC024)

```bash
pytest --junitxml=reports/pytest_results.xml -v
```

## Reports

- **JUnit XML:** `reports/pytest_results.xml`
- **Markdown Summary & Reconciliation:** `reports/test_summary.md`

## Configuration Overrides

`config/settings.py` reads optional environment variables:

- `KAFKA_BOOTSTRAP_SERVERS` (default: `localhost:9092`)
- `KAFKA_TOPIC` (default: `transactions`)
- `KAFKA_CONSUMER_GROUP` (default: `transactions-consumer-group`)
- `KAFKA_PRODUCER_RETRIES` (default: `3`)
- `KAFKA_CONSUMER_TIMEOUT_MS` (default: `5000`)

## Troubleshooting

- **Port `9092` already in use:** Check `docker ps` or `ss -tlnp | grep 9092` for another local Kafka broker and stop it before running `docker compose up -d`.
- **Container unhealthy / broker unreachable:** Inspect logs with `docker logs kafka-python-testing-broker`. If a stale volume causes KRaft `CLUSTER_ID` mismatch, remove only this project's volume with `docker compose down -v` and re-run `docker compose up -d --wait`.
- **Nonexistent topic auto-creation:** `KAFKA_AUTO_CREATE_TOPICS_ENABLE` is intentionally set to `"false"` so `TC024` verifies broker rejection of unknown topics. Always create topics explicitly via `create_topic_idempotent()` or `kafka-topics.sh`.
- **Docker Hub rate limits (HTTP 429):** Authenticate with `docker login` or pull via your configured registry mirror before running `docker compose up -d`.
