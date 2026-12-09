# Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
#### Synopsis
Publishes simulated Dell OpenManage Rack Scale telemetry to a Kafka topic.

#### Description
Dell OpenManage Rack Scale publishes telemetry to <Console Identifier>.metrics as
OpenTelemetry protobuf (ExportMetricsServiceRequest), one device per Kafka record.
This producer sends records in the same format so that the Vector pipeline and the
Grafana dashboard can be tried without an appliance.

#### Usage
Recommended (container): run `docker compose up` from the Telemetry stack directory.
"""

import logging
import math
import os
import random
import time
from typing import Final, List, Tuple

from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable
from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import ExportMetricsServiceRequest
from opentelemetry.proto.common.v1.common_pb2 import AnyValue, KeyValue

KAFKA_BOOTSTRAP_SERVERS: Final[str] = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:29093")
KAFKA_TOPIC: Final[str] = os.getenv("KAFKA_TOPIC", "omrs.metrics")
SEND_COUNT: Final[int] = int(os.getenv("SEND_COUNT", "0"))
SEND_INTERVAL_SECONDS: Final[int] = int(os.getenv("SEND_INTERVAL_SECONDS", "15"))
KAFKA_CONNECT_RETRY_SECONDS: Final[int] = int(os.getenv("KAFKA_CONNECT_RETRY_SECONDS", "5"))

DEVICES: Final[List[Tuple[str, str]]] = [("1001", "SERVER"), ("1002", "SERVER")]
# (metric name as published by OMRS, component, report type, base value, amplitude)
METRICS: Final[List[Tuple[str, str, str, float, float]]] = [
    ("polaris_device_temperature_reading", "CPU0 Temp", "CPUSensor", 62.0, 8.0),
    ("polaris_device_temperature_reading", "CPU1 Temp", "CPUSensor", 58.0, 8.0),
    ("polaris_device_cpu_usage", "System", "CPUMemMetrics", 40.0, 25.0),
    ("polaris_device_memory_usage", "System", "CPUMemMetrics", 55.0, 10.0),
    ("polaris_device_system_power_consumption", "system", "PowerMetrics", 4500.0, 900.0),
    ("polaris_device_total_cpu_power", "system", "PowerMetrics", 600.0, 120.0),
    ("polaris_device_total_memory_power", "system", "PowerMetrics", 150.0, 30.0),
    ("polaris_device_rpm_reading", "Fan 1A", "FanSensor", 5500.0, 900.0),
    ("polaris_device_rpm_reading", "Fan 1B", "FanSensor", 5300.0, 900.0),
    ("polaris_device_rx_bytes", "NIC.Slot.1-1", "NICStatistics", 0.0, 0.0),
    ("polaris_device_tx_bytes", "NIC.Slot.1-1", "NICStatistics", 0.0, 0.0),
    ("polaris_device_gpu_usage", "GPU.1", "GPUMetrics", 60.0, 30.0),
    ("polaris_device_psu_temperature_reading", "PSU.Slot.1", "PowerSupplyMetrics", 40.0, 4.0),
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger(__name__)


def attr(key: str, value: str) -> KeyValue:
    return KeyValue(key=key, value=AnyValue(string_value=value))


def build_request(device_id: str, device_type: str, tick: int, counters: dict) -> bytes:
    """Build one ExportMetricsServiceRequest for one device, like OMRS does."""
    request = ExportMetricsServiceRequest()
    resource_metrics = request.resource_metrics.add()
    resource_metrics.resource.attributes.extend([
        attr("device.id", device_id), attr("device.type", device_type),
        attr("telemetry.subsystem", "compute"), attr("telemetry.collection.type", "streaming"),
    ])
    scope = resource_metrics.scope_metrics.add()
    scope.scope.name = "dell.polaris.metric_streaming"
    scope.scope.version = "1.0.0"
    now_ns = time.time_ns()
    for name, component, report_type, base, amplitude in METRICS:
        metric = scope.metrics.add()
        metric.name = name
        point = metric.gauge.data_points.add()
        if name.endswith("_bytes"):
            key = (device_id, name)
            counters[key] = counters.get(key, 0) + random.randint(2_000_000, 4_000_000)
            point.as_double = float(counters[key])
        else:
            point.as_double = round(base + amplitude * math.sin(tick / 6.0) * random.uniform(0.6, 1.0), 2)
        point.time_unix_nano = now_ns
        point.attributes.extend([attr("component.id", component), attr("metric.report.type", report_type)])
    return request.SerializeToString()


def create_kafka_producer() -> KafkaProducer:
    while True:
        try:
            return KafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
        except NoBrokersAvailable:
            LOGGER.warning("Kafka not reachable at %s. Retrying in %ss...", KAFKA_BOOTSTRAP_SERVERS, KAFKA_CONNECT_RETRY_SECONDS)
            time.sleep(KAFKA_CONNECT_RETRY_SECONDS)


def main() -> None:
    producer = create_kafka_producer()
    counters: dict = {}
    tick = 0
    try:
        while SEND_COUNT <= 0 or tick < SEND_COUNT:
            for device_id, device_type in DEVICES:
                producer.send(KAFKA_TOPIC, key=f"d:{device_id}".encode(), value=build_request(device_id, device_type, tick, counters),
                              headers=[("content-type", b"application/x-protobuf")])
            LOGGER.info("[%s] Sent telemetry for %s devices", tick + 1, len(DEVICES))
            tick += 1
            time.sleep(SEND_INTERVAL_SECONDS)
    finally:
        producer.flush()
        producer.close()


if __name__ == "__main__":
    main()
