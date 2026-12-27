# Lab 10: the breach

[Back to the honeypot project](../../README.md) · [Exposure log](../09-exposure/README.md) · [Detection rules](../05-detection-rules/README.md)

> **Status:** breached. The VM was opened to the internet on 26 Dec 2026 (~17:22 IST) and real attackers logged in overnight. Investigation and clean-up still to come.

## What happened overnight

The VM was left exposed overnight. By the morning of 27 Dec 2026, several outside IP addresses had brute-forced the weak `administrator` password and logged in. None of these are mine — my own test IP is filtered out.

```kql
DeviceLogonEvents
| where TimeGenerated > ago(20h)
| where DeviceName startswith "corp-na01-fs02"
| where RemoteIPType == "Public"
| where RemoteIP != "<my own IP>"
| summarize Attempts=count(), Fails=countif(ActionType=="LogonFailed"),
            Wins=countif(ActionType=="LogonSuccess"),
            Accounts=make_set(AccountName,8), Last=max(TimeGenerated) by RemoteIP
| order by Attempts desc
```

![Overnight brute-force and successful logons](images/01-overnight-bruteforce.png)

| Attacker IP | Attempts | Failed | Succeeded | Usernames tried |
|---|---|---|---|---|
| 194.180.48.149 | 77 | 75 | 2 | administrator, user, dell, administrateur, lenovo, system, manager |
| 194.180.49.143 | 22 | 20 | 2 | administrator, administrador, support, sistema, dell |
| 194.180.48.163 | 5 | 0 | 4 | administrator |
| 194.180.48.161 | 2 | 0 | 2 | administrator |

**Reading it:**
- The first two IPs show a classic password spray: dozens of failures across many common usernames, then a success once the weak password was guessed.
- The last two logged in cleanly, which suggests the password was already known or shared between the attackers.
- The source block `194.180.48.0/24` and `194.180.49.0/24` is a known abuse and hosting range.

These IPs are the first indicators of compromise (IOCs) for the report.

## Still to do (Phase 7 onward)

- [ ] Record the exact first successful login time, for the delay between exposure and breach
- [ ] See what the attackers did after logging in (processes, files, new accounts)
- [ ] Check whether MySQL and the fake data were touched
- [ ] Capture the post-breach investigation package, then isolate the VM
- [ ] Clean up, harden and restore
- [ ] Write the incident report

## Credit

The lab is the LOG(N) Pacific Cyber Range guided project. The attacker activity is real, from the open internet. Claude (AI) ran the queries and wrote these notes.
