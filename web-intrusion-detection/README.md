# Web intrusion detection system

Group project for B.Tech Project-I (BCSE497J), VIT Vellore, 2025. **Grade: S**

Three-person team, with a faculty supervisor.

> Written up in December 2026 from the project reports. The code is not here yet.

## What it does

The system checks web requests in two layers.

1. **ModSecurity** with the OWASP Core Rule Set catches known attack patterns.
2. A **machine-learning model** (XGBoost) scores requests using features such as URL length, parameter count, special-character ratio and entropy, then classifies the attack type (SQL injection, XSS, path traversal, command injection).

It was trained and evaluated on public datasets: **CSIC 2010** for safe-vs-malicious detection and a web-application payloads set for attack types.

## My part

- Led the team and presented the work at faculty reviews
- Designed how the firewall, log processor, model and dashboard fit together
- Reviewed the code and report with the teammate who led the coding

## How it went

| Stage | What happened |
|---|---|
| Review 1 | The model did not work |
| After Review 1 | We moved from Random Forest to XGBoost for faster predictions |
| Review 2 (Sep 2025) | 95.3% accuracy on the dataset's test set |
| Final report (Nov 2025) | Submitted with XGBoost |
| Later testing | It missed attacks that were not in the training data |

## What I learned

The model scored 95.3% on the data it was trained and tested on, then missed attacks that did not look like anything in that data. A high accuracy number measured how well it had learned our datasets, not how well it would catch a new attack.

This is why my next project, [soc-detection-benchmark](https://github.com/nk9390/soc-detection-benchmark), tests detections against many attack variants and runs a harmless control action in every trial, so a missed attack is never confused with a broken log.

## Credit

This was a team project, and a teammate led the coding. This README was written with help from Claude (AI) and checked against the reports.
