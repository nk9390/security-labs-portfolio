# Architecture

> **Status:** this is the plan. I will mark each part as confirmed once I have evidence from my own VM.

![Honeypot architecture](../images/architecture.svg)

A Windows 11 VM runs MySQL with fake data. Two separate systems record what happens on it, and Sentinel rules search those records for signs of an attack.

## Parts

| Part | Job | Confirmed |
|---|---|---|
| Firewall (NSG) | Controls who can reach the VM | `TODO` |
| RDP, port 3389 | A way in for attackers, once exposed | `TODO` |
| MySQL, port 3306 | A second way in, with fake data to find | `TODO` |
| `mysql_general.log` | Records MySQL connections and queries | `TODO` |
| Azure Monitor Agent (AMA) | Sends that log file to Log Analytics | `TODO` |
| Data collection rule (DCR) | Tells the agent which file to read and which table to fill | `TODO` |
| Defender sensor | Records logons, processes, network and file activity | `TODO` |
| Log Analytics | Stores everything for KQL searches | `TODO` |
| Microsoft Sentinel | Runs my rules and raises alerts | `TODO` |

## Two log paths

The two paths do not depend on each other, so I can tell which one is broken.

| Path | Ends up in | If it is empty, check |
|---|---|---|
| MySQL → log file → AMA → Log Analytics | `MySQLAudit_CL` | General log on, file path, agent, collection rule |
| Defender sensor → Defender → Log Analytics | `DeviceLogonEvents` and other Device tables | Whether the VM is connected to Defender |

Defender data does **not** travel through the Azure Monitor Agent.

## Phases

| Phase | Work | Firewall |
|---|---|---|
| 1 | Create the VM | My IP only |
| 2 | Connect Defender | My IP only |
| 3 | Install MySQL, turn on its log, send it to Log Analytics | My IP only |
| 4 | Create the rules and trigger each one myself | My IP only |
| 5 | Add the weak account and expose the VM | Open |
| 6 | Investigate, isolate and report | Closed or isolated |

## Decisions

| Decision | Reason |
|---|---|
| Expose the VM last | If logging or a rule is broken, the first attack is lost |
| Add weak passwords last | They are not needed for the build, and an early mistake would let someone in |
| Use fake data only | Everything on the VM should be treated as stolen |
| Keep outbound limits | They reduce the chance of the VM being used to attack others |
| Keep a VM name that does not say "honeypot" | An attacker who gets in can see the name |

## Known limits

- MySQL does not write its general log by default, so it must be turned on.
- The general log keeps full queries, which can include sensitive text. That is acceptable here because the data is fake.
- An attacker with admin access could stop the agent or delete the log file. A sudden silence in the logs is also a signal.
- Logs take time to arrive, so an alert is never instant. Measuring that delay is part of this project.
