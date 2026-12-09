<!--
Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Dell OpenManage Rack Scale alerts in Grafana

Dell OpenManage Rack Scale (OMRS) publishes alerts to the Kafka topic `<Console Identifier>.alerts`.
This stack reads the topic with Vector, stores each alert in [VictoriaLogs](https://docs.victoriametrics.com/victorialogs/),
and shows them in a Grafana table with system, severity and acknowledgement filters.

## Message format

With schema profile `POLARIS_V2` (OME-compatible, the latest profile), each Kafka record is:

```json
{"Data":[{"AlertId":123,"Severity":16,"Timestamp":"20261202T201244Z","Description":"Device went offline.",
  "EEMIMessageId":"CDEV6130","IsAcknowledged":false,"AlertIdentifier":"ABC1234","UpdatedTimeStamp":null}]}
```

`Severity` values: 1 Unknown, 2 Info, 4 Normal, 8 Warning, 16 Critical. `AlertIdentifier` is the device service tag.

## Components

| Service | Purpose | Port |
|---------|---------|------|
| `vector` | Reads `<prefix>.alerts`, writes one VictoriaLogs entry per alert | 8687 (API) |
| `victorialogs` | Alert storage, 30-day retention | 9428 |
| `grafana` | **Alert Logs** dashboard (VictoriaLogs plugin 0.14.3) | 3000 |
| `kafka`, `redpanda`, `omrs_alerts_producer` | Demo broker, Kafka UI and sample producer; not needed with a real OMRS appliance | 29092, 8080 |

## Run against your Kafka cluster

```bash
export KAFKA_BOOTSTRAP_SERVERS=kafka-broker-01:9092
export KAFKA_TOPIC_ALERTS=omrs.alerts
docker compose up -d grafana vector victorialogs
```

Open `http://<docker-host>:3000` (default login `admin` / `admin`, change it at first sign-in).

## Run the self-contained demo

```bash
docker compose up -d
```

The sample producer publishes [omrsKafkaALERTS.json](./producer/app/omrsKafkaALERTS.json) every 5 seconds with rotating values.

## Files

| File | Purpose |
|------|---------|
| [vector/vector.yaml](./vector/vector.yaml) | Kafka source, alert flattening, VictoriaLogs sink |
| [grafana/dashboards/alert-logs-dashboard.json](./grafana/dashboards/alert-logs-dashboard.json) | Dashboard definition |
| [grafana/provisioning](./grafana/provisioning) | Datasource and dashboard provisioning |
