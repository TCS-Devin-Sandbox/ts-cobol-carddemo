# Apache Kafka Python E2E Test Execution Summary

## Environment Details

| Component | Value |
|---|---|
| Operating System | Ubuntu 22.04.5 LTS (`Linux 6.8.0-1060-aws x86_64`) |
| Python Version | `3.11.18` (`/home/ubuntu/envs/kafka-py311/bin/python`) |
| Docker Engine | `29.10.0` (build `fdd4b8e`) |
| Docker Compose | `v5.8.0` |
| Apache Kafka Image | `apache/kafka:4.4.0` (KRaft mode, single-node broker+controller) |
| Kafka Container | `kafka-python-testing-broker` — Status: `Up (healthy)` |
| Bootstrap Server | `localhost:9092` (host) / `kafka:29092` (internal) |
| Python Packages | `kafka-python==3.0.13`, `pytest==9.2.0`, `pytest-timeout==2.4.0` |
| Primary Topic Config | `transactions` — `PartitionCount: 1`, `ReplicationFactor: 1`, `Leader: 1`, `Replicas: 1`, `Isr: 1`, `min.insync.replicas=1`, `KAFKA_AUTO_CREATE_TOPICS_ENABLE=false` |

## Pytest Execution Summary

- **Execution Timestamp (UTC):** `2026-12-18T10:30:53.865316+00:00`
- **JUnit XML Report:** `reports/pytest_results.xml`
- **Total Test Cases:** `24`
- **Passed:** `24`
- **Failed:** `0`
- **Errors:** `0`
- **Skipped:** `0`
- **Pass Percentage:** `100.0%` (`24 / 24`)
- **Total Duration:** `14.862s`

## Producer / Consumer Message Reconciliation (`transactions` Topic)

Executed `producer/producer.py` against `test_data/transactions.json` followed by `consumer/consumer.py --max-messages 20`:

| Metric | Value |
|---|---|
| Topic | `transactions` (partition `0`, offsets `0..19`) |
| Published Messages | `20` (`TXN-0001` through `TXN-0020`, all broker acks confirmed) |
| Consumed Messages | `20` (elapsed `0.265s`) |
| Valid Consumed Payloads | `20` |
| Invalid / Malformed Payloads | `0` / `0` |
| Missing Transaction IDs | `0` |
| Extra Transaction IDs | `0` |
| Unexpected Duplicate IDs | `0` |
| Payload Field Mismatches | `0` |
| Published Total Amount | `20245.44` |
| Consumed Total Amount | `20245.44` |
| Reconciliation Verdict | **PASS (`reconciled=True`)** |

## Per-Test-Case Results (TC001–TC024)

| Test ID | Module | Test Function | Status | Duration (s) | Failure Reason |
|---|---|---|---|---|---|
| TC001 | `tests.test_producer` | `test_tc001_producer_connection` | PASSED | 0.105 | None |
| TC002 | `tests.test_producer` | `test_tc002_producer_publish_single_message` | PASSED | 0.163 | None |
| TC003 | `tests.test_producer` | `test_tc003_producer_json_serialization` | PASSED | 0.185 | None |
| TC004 | `tests.test_producer` | `test_tc004_producer_message_key` | PASSED | 0.310 | None |
| TC005 | `tests.test_producer` | `test_tc005_producer_multi_publish` | PASSED | 0.212 | None |
| TC006 | `tests.test_producer` | `test_tc006_producer_broker_unavailable` | PASSED | 2.002 | None |
| TC007 | `tests.test_consumer` | `test_tc007_consumer_subscription` | PASSED | 0.327 | None |
| TC008 | `tests.test_consumer` | `test_tc008_consumer_message_consumption` | PASSED | 0.317 | None |
| TC009 | `tests.test_consumer` | `test_tc009_consumer_json_deserialization` | PASSED | 0.306 | None |
| TC010 | `tests.test_consumer` | `test_tc010_consumer_required_field_validation` | PASSED | 0.305 | None |
| TC011 | `tests.test_consumer` | `test_tc011_consumer_empty_topic` | PASSED | 1.093 | None |
| TC012 | `tests.test_consumer` | `test_tc012_consumer_poll_timeout` | PASSED | 1.121 | None |
| TC013 | `tests.test_end_to_end` | `test_tc013_e2e_single_message` | PASSED | 0.314 | None |
| TC014 | `tests.test_end_to_end` | `test_tc014_e2e_twenty_messages` | PASSED | 0.336 | None |
| TC015 | `tests.test_end_to_end` | `test_tc015_e2e_transaction_id_consistency` | PASSED | 0.334 | None |
| TC016 | `tests.test_end_to_end` | `test_tc016_e2e_amount_consistency` | PASSED | 0.343 | None |
| TC017 | `tests.test_end_to_end` | `test_tc017_e2e_partition_ordering` | PASSED | 0.331 | None |
| TC018 | `tests.test_end_to_end` | `test_tc018_e2e_data_integrity` | PASSED | 0.335 | None |
| TC019 | `tests.test_negative_scenarios` | `test_tc019_negative_malformed_json` | PASSED | 0.418 | None |
| TC020 | `tests.test_negative_scenarios` | `test_tc020_negative_missing_fields` | PASSED | 0.314 | None |
| TC021 | `tests.test_negative_scenarios` | `test_tc021_negative_invalid_amounts` | PASSED | 0.320 | None |
| TC022 | `tests.test_negative_scenarios` | `test_tc022_negative_duplicate_transaction_ids` | PASSED | 0.309 | None |
| TC023 | `tests.test_negative_scenarios` | `test_tc023_negative_bad_broker_config` | PASSED | 2.010 | None |
| TC024 | `tests.test_negative_scenarios` | `test_tc024_negative_nonexistent_topic` | PASSED | 3.011 | None |

## Issues Found and Fixed During Execution

1. **`kafka-python==3.0.13` error & config API changes:** `kafka-python` 3.x removed `NoBrokersAvailable` (raising `KafkaTimeoutError` / `KafkaConnectionError` on unreachable brokers) and replaced `api_version_auto_timeout_ms` with `bootstrap_timeout_ms`. Added a compatibility tuple `BROKER_UNAVAILABLE_ERRORS` in `utils/kafka_utils.py` and switched client configs to `bootstrap_timeout_ms`.
2. **`describe_topics()` metadata key change:** `kafka-python` 3.x returns `replica_nodes` instead of `replicas` in partition metadata. Updated `validate_topic_config()` to read `replica_nodes` with fallback to `replicas`.
3. **TC001 initial failure (`bootstrap_connected()` returned `False`):** In `kafka-python` 3.x, the temporary `bootstrap-0` connection is closed immediately once cluster metadata is loaded and the client connects to broker `node_id=1`. Added `TransactionProducer.is_connected()` to verify live cluster metadata and partition discovery (`partitions_for()`), after which all 24/24 tests passed across consecutive runs.
