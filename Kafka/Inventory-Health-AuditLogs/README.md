<!--
Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Dell OpenManage Rack Scale health, inventory and audit logs in Grafana

This stack reads three Dell OpenManage Rack Scale (OMRS) Kafka topics with Vector, stores one entry per device or
audit record in [VictoriaLogs](https://docs.victoriametrics.com/victorialogs/), and shows them on one Grafana dashboard.

| Topic | Message (schema profile `POLARIS_V2`) | Stored entry |
|-------|---------------------------------------|--------------|
| `<prefix>.health` | `{"System":[{Identifier, CollectionTime, GlobalHealth, PowerState, ConnectionState, PoweredOnTime, Issues[]}]}` | `record_type=health`, identifier, health (Healthy/Warning/Critical/Unknown), power state, issue count |
| `<prefix>.inventory` | `{"System":[{Identifier, CollectionTime, Component:[{ComponentType, Data:[{DataId, Properties}]}]}]}` | `record_type=inventory`, identifier, model, device type, section counts |
| `<prefix>.audit-logs` | `{"Data":[{CreateDate, Category, Message, MessageId, MessageArguments, Severity, UserName, UserInterface, IpAddress}]}` | `record_type=audit`, message, message ID, category, user, interface |

`GlobalHealth` values: 1000 Healthy, 2000 Unknown, 3000 Warning, 4000 Critical.

## Components

| Service | Purpose | Port |
|---------|---------|------|
| `vector` | Reads the three topics and flattens each record | 8688 (API) |
| `victorialogs` | Storage, 30-day retention | 9429 |
| `grafana` | **Health, Inventory and Audit Logs** dashboard | 3002 |
| `kafka`, `redpanda` | Demo broker and Kafka UI | 29094, 8082 |

## Run against your Kafka cluster

```bash
export KAFKA_BOOTSTRAP_SERVERS=kafka-broker-01:9092
export KAFKA_TOPIC_HEALTH=omrs.health KAFKA_TOPIC_INVENTORY=omrs.inventory KAFKA_TOPIC_AUDIT=omrs.audit-logs
docker compose up -d grafana vector victorialogs
```

Open `http://<docker-host>:3002` (default login `admin` / `admin`).
