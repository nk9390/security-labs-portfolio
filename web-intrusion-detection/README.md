# Web intrusion detection system

Group project for B.Tech Project-I (BCSE497J), VIT Vellore, 2025. **Grade: S**

Three-person team, with a faculty supervisor.

> Written up in December 2026 from the project reports. The code is not here yet.

## What it does

The system checks web requests in two layers.

1. **ModSecurity** with the OWASP Core Rule Set catches known attack patterns.
2. A **machine-learning model** scores requests using features such as length, parameter count, special characters and entropy.

A log processor connects the two layers, and a dashboard shows the results. The targets were web attacks such as SQL injection, cross-site scripting, path traversal and command injection.

## My part

- Led the team and presented the work at faculty reviews
- Designed how the firewall, log processor, model and dashboard fit together
- Reviewed the code and report with the teammate who led the coding

## How it went

| Stage | What happened |
|---|---|
| Review 1 | The model did not work |
| After Review 1 | We replaced Random Forest with XGBoost, looking for a faster method |
| Review 2 (September 2025) | 95.3% detection accuracy shown on the dashboard |
| Final report (November 2025) | Submitted with XGBoost |
| Later tests | The system missed attacks, and we did not find the cause |

## What I learned

When the later tests failed, I could not tell whether the model, the data or something we had broken was to blame. A single accuracy number does not answer that.

This is why my next project, [soc-detection-benchmark](https://github.com/nk9390/soc-detection-benchmark), runs a harmless control action in every trial, so a broken log is not counted as a missed attack.

## Credit

This was a team project, and a teammate led the coding. This README was written with help from Claude (AI) and checked against the reports.
