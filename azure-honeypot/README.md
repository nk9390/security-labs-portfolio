<p align="center">
  <img src="images/banner.svg" alt="Azure Honeypot: how long until I noticed?" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-building-F2A93B?style=flat-square" alt="Status: building">
  <img src="https://img.shields.io/badge/cloud-Azure-2F81F7?style=flat-square" alt="Azure">
  <img src="https://img.shields.io/badge/SIEM-Microsoft%20Sentinel-2F81F7?style=flat-square" alt="Microsoft Sentinel">
  <img src="https://img.shields.io/badge/EDR-Defender%20for%20Endpoint-2F81F7?style=flat-square" alt="Defender for Endpoint">
  <img src="https://img.shields.io/badge/queries-KQL-2F81F7?style=flat-square" alt="KQL">
</p>

<p align="center">
  <a href="#progress">Progress</a> ·
  <a href="#results">Results</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#detections">Detections</a> ·
  <a href="#what-the-rules-missed">What the rules missed</a> ·
  <a href="reports/incident-report.md">Incident report</a>
</p>

> **Status:** breached, isolated and hardened. The [incident report](reports/incident-report.md) is a draft. Every `TODO` below is a result I do not have yet.

## The question

When a real attacker gets in, **how long does it take for the evidence to reach the SIEM, and for a rule to fire?**

The plan is to put a deliberately weak Windows 11 and MySQL server on the internet, with detections written before it is opened, and to measure the delay at each step.

## Progress

| # | Task | Status | Notes |
|---|---|---|---|
| 1 | Create a practice VM | Done | [VM setup](labs/01-vm-setup/README.md) |
| 2 | Restrict access with firewall rules (NSG) | Next | |
| 3 | Networking and cleanup | To do | |
| 4 | Telemetry, logging and KQL (SecOps 2) | In progress | [KQL practice](labs/04-kql-practice/README.md) |
| 5 | Sentinel detection rules (SecOps 4) | Done | [Detection rules](labs/05-detection-rules/README.md) |
| 6 | Read the live breach lab and its rules (SecOps 6) | To do | |
| 7 | Build the honeypot VM and send logs | Done | [Build log](labs/07-honeypot-build/README.md) |
| 8 | Test the rules with my own logins | To do | |
| 9 | Expose the server and record the time | Done | [Exposure log](labs/09-exposure/README.md) |
| 10 | Investigate the breach and write the report | In progress | [The breach](labs/10-breach/README.md) |

## Results

| Measure | Result |
|---|---|
| Exposed at (UTC) | 26 Dec 2026, about 11:52 |
| Exposure to first login attempt | `TODO` |
| Exposure to first successful break-in | MySQL: about 2 h 28 min. Windows: about 11 h |
| Failed logins / unique IP addresses | `TODO` / `TODO` |
| Attack to log arrival, median and 95th percentile | `TODO` / `TODO` |
| Attack to alert, median | `TODO` |
| Attacks caught / missed by my rules | `TODO` / `TODO` |

**In one sentence:** `TODO`

## Architecture

<p align="center">
  <img src="images/architecture.svg" alt="MySQL logs reach Log Analytics through the Azure Monitor Agent, while Defender data takes its own path; Sentinel rules search both" width="100%">
</p>

MySQL logs and Defender data leave the VM on two separate paths. [Parts, phases and decisions](docs/architecture.md)

Three timestamps matter: **T0** when the attacker acts, **T1** when the log arrives, and **T2** when the alert appears.

## Method

| Phase | What happens | Evidence |
|---|---|---|
| 1. Build | Windows 11 VM with all inbound traffic blocked, connected to Defender | `TODO` |
| 2. Log | MySQL with fake data; query log sent to Sentinel | `TODO` |
| 3. Detect | Rules written and tested against my own logins | `TODO` |
| 4. Expose | Credentials weakened, firewall opened, exact time recorded | Done |
| 5. Respond | VM isolated once a breach is confirmed | `TODO` |
| 6. Measure | Delay calculated; missed activity reviewed; rules changed and retested | `TODO` |

## Detections

| Rule | Catches | ATT&CK | Tested | Fired on a real attack |
|---|---|---|---|---|
| [MySQL login success](queries/01-mysql-login-success.kql) | Remote login to the database | T1078 | `TODO` | `TODO` |
| [RDP guessing, then success](queries/02-rdp-bruteforce-success.kql) | Password guessing that worked | T1110 | `TODO` | `TODO` |
| [Database destruction](queries/03-database-destruction.kql) | Databases being dropped | T1485 | `TODO` | `TODO` |

The delay measurements come from [04-detection-delay.kql](queries/04-detection-delay.kql).

### Matching failed logins safely

MySQL starts its connection IDs again after a restart. If a rule ignores every ID that ever failed, an old failure can hide a new successful login. My query only treats a login as failed when the denial has the same ID **and** happened within 30 seconds.

## What the rules missed

| Activity | Why it was missed | Change made | Result after retest |
|---|---|---|---|
| `TODO` | `TODO` | `TODO` | `TODO` |

## Safety

Rules I am setting for this project:

- Run in a training cyber range with restricted outbound traffic
- Fake data only, with no personal accounts or reused passwords on the VM
- No contact with attackers, and no visits to their links
- Isolate the VM after a confirmed breach and delete it at the end

## Limits

- One server, exposed for a short time, so the results do not describe all attacks
- `TODO: add limits found during the project`

## Repository

```
labs/       notes from each preparation step
images/     banner and architecture diagram
docs/       design notes: parts, log paths, phases and decisions
queries/    detection and measurement queries (KQL)
reports/    incident report
references/ study notes I am following (KQL textbook, PDF)
```

## Credits

This project started from a guided LOG(N) Pacific cyber range lab. `TODO: list exactly what the lab provided and what I added, once it is finished.`

I also studied [Rahul Patnala's honeypot write-up](https://github.com/Rahulpatnala-99999/live-breach-and-incident-response-honeypot) while planning mine. I will only report results from my own server.

**Karthikey Nori** · [github.com/nk9390](https://github.com/nk9390)
