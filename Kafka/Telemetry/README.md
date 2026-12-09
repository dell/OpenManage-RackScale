<!--
Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Dell OpenManage Rack Scale telemetry in Grafana

Dell OpenManage Rack Scale (OMRS) publishes telemetry to the Kafka topic `<Console Identifier>.metrics`.
This stack decodes the records with Vector, writes them to [VictoriaMetrics](https://docs.victoriametrics.com/)
and shows them on a Grafana dashboard.

## Message format

Telemetry is always OpenTelemetry protobuf, message `opentelemetry.proto.collector.metrics.v1.ExportMetricsServiceRequest`,
one device per Kafka record, regardless of the message format version set for the other data sources.

| Level | Field | Example |
|-------|-------|---------|
| Kafka key | device key | `p:<appliance-id>:d:<device-id>` |
| Kafka headers | `content-type`, `x-polaris-category`, `x-polaris-device-id`, `x-polaris-schema` | `application/x-protobuf`, `metrics` |
| Resource attributes | `device.id`, `device.type`, `device.ip`, `group_ids`, `telemetry.subsystem`, `telemetry.collection.type` | `SERVER`, `compute`, `streaming` |
| Scope | name and version | `dell.polaris.metric_streaming` `1.0.0` |
| Metric | gauge name | `polaris_device_temperature_reading` |
| Data point attributes | `component.id`, `metric.report.type`, `metric.configuration.id` | `CPU0 Temp`, `CPUSensor` |

Vector stores each data point as a gauge named `omrs_<metric>` (the `polaris_device_` prefix is replaced) with the
labels `device_id`, `device_type`, `subsystem`, `component` and `report_type`.

## Components

| Service | Purpose | Port |
|---------|---------|------|
| `vector` | Reads `<prefix>.metrics`, decodes protobuf with [otlp_metrics.desc](./vector/otlp_metrics.desc), remote-writes gauges | 8686 (API) |
| `victoriametrics` | Time-series storage | 8428 |
| `grafana` | **Telemetry Dashboard** | 3080 |
| `kafka`, `redpanda`, `omrs_telemetry_producer` | Demo broker, Kafka UI and an OpenTelemetry sample producer | 29093, 8090 |

## Run against your Kafka cluster

```bash
export KAFKA_BOOTSTRAP_SERVERS=kafka-broker-01:9092
export KAFKA_TOPIC_METRICS=omrs.metrics
docker compose up -d grafana vector victoriametrics
```

Open `http://<docker-host>:3080` (default login `admin` / `admin`).

## Dashboard panels

Devices reporting telemetry, highest temperature, total system power, average CPU usage, temperature, CPU usage,
power consumption, fan speed, NIC throughput, GPU usage, memory usage, PSU temperature, drive temperature, drive
life remaining, airflow and rack temperature delta, voltage and current, GPU tensor core usage and GPU clock frequency.
Filter by device ID and component.

## Regenerating the protobuf descriptor

`otlp_metrics.desc` is built from [opentelemetry-proto](https://github.com/open-telemetry/opentelemetry-proto) v1.3.2:

```bash
protoc --include_imports --descriptor_set_out=otlp_metrics.desc -I . \
  opentelemetry/proto/collector/metrics/v1/metrics_service.proto
```
