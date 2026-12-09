<!--
Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Dell OpenManage Rack Scale integration with Kafka

## Overview

Dell OpenManage Rack Scale (OMRS) streams device data to an external Kafka cluster through
**Application Settings > Third-Party Integrations > Remote Connectivity**. This folder provides
reference pipelines that read those Kafka topics with [Vector](https://vector.dev) and visualize
them in Grafana.

| Solution | Kafka topic | Description | Stack |
|----------|-------------|-------------|-------|
| [Alerts](./Alerts) | `<prefix>.alerts` | Alert table with severity and system filters | Kafka → Vector → VictoriaLogs → Grafana |
| [Telemetry](./Telemetry) | `<prefix>.metrics` | Time-series charts (temperature, CPU, power, fans, NIC, GPU) | Kafka → Vector → VictoriaMetrics → Grafana |
| [Inventory-Health-AuditLogs](./Inventory-Health-AuditLogs) | `<prefix>.health`, `<prefix>.inventory`, `<prefix>.audit-logs` | Device health, inventory summary and audit log tables | Kafka → Vector → VictoriaLogs → Grafana |

`<prefix>` is the **Console Identifier** entered in the Remote Connectivity wizard.

> **Note**: These solutions are reference examples. They are not a complete set of possible Grafana visualizations.

## Message formats

| Data source | Topic | Format |
|-------------|-------|--------|
| Alerts | `<prefix>.alerts` | JSON, OME-compatible: `{"Data":[{AlertId, Severity, Timestamp, Description, EEMIMessageId, IsAcknowledged, AlertIdentifier, UpdatedTimeStamp}]}` |
| Health | `<prefix>.health` | JSON: `{"System":[{Identifier, CollectionTime, GlobalHealth, PowerState, ConnectionState, PoweredOnTime, Issues[]}]}` |
| Inventory | `<prefix>.inventory` | JSON: `{"System":[{Identifier, CollectionTime, IsCompleteSnapshot, Component:[{ComponentType, Data:[{DataId, Properties}]}]}]}` |
| Audit logs | `<prefix>.audit-logs` | JSON: `{"Data":[{CreateDate, Category, Message, MessageId, MessageArguments, Severity, UserName, UserInterface, IpAddress}]}` |
| Telemetry | `<prefix>.metrics` | OpenTelemetry protobuf `ExportMetricsServiceRequest`, one device per record (gauge data points with `device.id`, `device.type`, `component.id` and `metric.report.type` attributes) |

The JSON pipelines in this folder expect the OME-compatible message format, version 2, for Alerts, Health,
Inventory, and Audit Logs. Telemetry is always OpenTelemetry protobuf.

### Set the message format

The Remote Connectivity wizard doesn't set the message format. After you finish the wizard, set it once through the
OMRS REST API. Disable the destination, then send a `PATCH` with the quoted ETag of the destination in `If-Match`. The
request must include the message format version for each data source:

```bash
curl -k -X PATCH https://<omrs>/api/v1/DataExportService/Destinations/<destination-id> \
  -H "X-Auth-Token: <token>" -H 'If-Match: "<etag>"' -H "Content-Type: application/json" \
  -d '{"categoryBindings":[
        {"category":"INVENTORY","topic":"omrs.inventory","schemaProfile":"POLARIS_V2"},
        {"category":"HEALTH","topic":"omrs.health","schemaProfile":"POLARIS_V2"},
        {"category":"ALERTS","topic":"omrs.alerts","schemaProfile":"POLARIS_V2"},
        {"category":"METRICS","topic":"omrs.metrics","schemaProfile":"POLARIS_V2"},
        {"category":"AUDIT_LOGS","topic":"omrs.audit-logs","schemaProfile":"POLARIS_V2"}]}'
```

Then validate the new revision and enable it. Later edits in the wizard keep the version that you set. The white
paper *Visualizing Alerts and Telemetry in Grafana through Kafka with Dell OpenManage Rack Scale* describes the
complete API sequence.

## Prerequisites
* **Dell OpenManage Rack Scale** 1.0 or later with Remote Connectivity configured
* **Docker** with Docker Compose, or **Podman** with podman-compose
* Network access from the Docker host to the Kafka brokers that OMRS publishes to

## Getting started

Each solution is self-contained with its own `docker-compose.yml`. Point it at your Kafka cluster and topics:

```bash
export KAFKA_BOOTSTRAP_SERVERS=kafka-broker-01:9092
export KAFKA_TOPIC_ALERTS=omrs.alerts        # Alerts
export KAFKA_TOPIC_METRICS=omrs.metrics      # Telemetry
cd Alerts && docker compose up -d grafana vector victorialogs
```

Without these variables, each stack starts its own demo Kafka broker and, for Alerts and Telemetry, a sample producer.

## Troubleshooting

See the [Kafka Troubleshooting Guide](./troubleshooting-guide.md).

## Authors
* **Mohiadeen Ameer**
