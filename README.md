<!--
Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Dell OpenManage Rack Scale Samples

This repository hosts reference implementations and samples for Dell OpenManage Rack Scale (OMRS). The samples
show how to consume the data that OMRS exports and how to integrate it with common open-source tools. Each sample is
self-contained, so you can run it as is or copy it into your own environment and adapt it.

## Contents

| Folder | Description |
|--------|-------------|
| [Kafka](./Kafka) | Visualize OMRS alerts, telemetry, health, inventory, and audit logs in Grafana. OMRS Data Export publishes the data to Kafka, Vector reads the topics, and VictoriaLogs and VictoriaMetrics store it. |

Each folder has its own README with prerequisites, setup steps, and troubleshooting information.

## Dell OpenManage Rack Scale documentation

* [Dell OpenManage Rack Scale product page](https://www.dell.com/en-us/learn/lp/poweredge-openmanage-rack-scale)
* [Dell OpenManage Rack Scale documentation](https://www.dell.com/support/home/en-us/product-support/product/openmanage-rack-scale/docs)
* [Dell OpenManage Rack Scale 1.0 User Guide](https://dl.dell.com/content/manual33068782-dell-openmanage-rack-scale-1-0-user-s-guide.pdf?language=en-us)
* [Dell Technologies Info Hub](https://infohub.delltechnologies.com) for technical white papers, including *Visualizing Alerts and Telemetry in Grafana through Kafka with Dell OpenManage Rack Scale*
* [Dell Support](https://www.dell.com/support/home/en-us)

## Getting started

1. Configure Kafka export in OMRS on the **Application Settings > Third-Party Integrations > Remote Connectivity** page.
   For details, see the OMRS User Guide.
2. Open the folder of the sample that you want to use, and follow its README.

The samples are reference examples, not hardened production deployments. Review the security, retention, and
scaling settings before you use them in production.

## Feedback

To report a problem or request a feature, open an issue on the
[issues page](https://github.com/dell/OpenManage-RackScale/issues). Include the OMRS version, the sample that you
used, the exact steps or commands that you ran, and any error messages.

## Authors

* **Mohiadeen Ameer**

## Current Maintainer

Mohiadeen Ameer

If you have any questions that don't fall into the requests or problems category, feel free to reach out to
mohiadeen.ameer(at)dell(dot)com.

## License

Copyright (c) 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

Licensed under the Apache License, Version 2.0. See [LICENSE](./LICENSE) for details.
