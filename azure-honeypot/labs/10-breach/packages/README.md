# Investigation packages (forensic evidence)

These are the raw **Microsoft Defender "Collect investigation package"** snapshots
of `corp-na01-fs02`, kept as proof that the forensic collection step was actually
run. Each package is a ZIP that Defender builds on the live endpoint.

This is lab data from the **LOG(N) Pacific Cyber Range** — a throwaway Azure VM
with a recycled public IP and generic lab accounts (`nori`, `administrator`).
It is kept here deliberately as evidence, not as production data.

## The two snapshots

| Snapshot | When | Why |
|---|---|---|
| Pre-breach | 26 Dec 2026 (clean baseline, before the overnight breach) | Clean baseline |
| Post-breach | 27 Dec 2026, 12:18 IST (~19 h after exposure) | Breached state, for comparison |

The before/after pair is what makes the incident report credible: you can diff the
clean machine against the compromised one.

## What a package contains

Defender's package includes, among other things: autoruns, installed programs,
network connections, prefetch files, running processes, scheduled tasks,
services, and the Windows security event logs — the raw material for the Phase 7
analysis.

## A note on size

If a ZIP is under ~50 MB it sits in this folder directly. If it is larger than
GitHub's 100 MB per-file limit, it is attached to a **GitHub Release** on this repo
instead (so it stays public as proof without bloating the git history), and linked
from here.

- Pre-breach package: [`pre-breach_MDE_Investigation_Package.zip`](pre-breach_MDE_Investigation_Package.zip) — 14 MB, collected 26 Dec 2026
- Post-breach package: [`post-breach_MDE_Investigation_Package.zip`](post-breach_MDE_Investigation_Package.zip) — collected 27 Dec 2026, 12:18 IST
