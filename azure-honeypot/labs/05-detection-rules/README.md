# Lab 5: detection rules

[Back to the honeypot project](../../README.md) · [How the VM was built](../07-honeypot-build/README.md)

> **Status:** in progress. The first query has been tested, but no rule has been created yet. The VM is still closed to the internet.

The rules are written **before** the VM is opened, so that the first real break-in raises an alert.

| Rule | Data source | Alerts on | Status |
|---|---|---|---|
| VM logon | `DeviceLogonEvents` | A successful logon as `administrator` or `guest` | Query tested on the lab's example VM |
| MySQL login | `MySQLAudit_CL` | A successful MySQL login | `TODO` |

## Rule 1: successful logon to the VM

```kql
let MyDevice = "YOUR-VM";
DeviceLogonEvents
| where DeviceName == MyDevice
| where AccountName in~ ("administrator", "guest")
| where ActionType == "LogonSuccess"
| project TimeGenerated, RemoteIP, AccountName, DeviceName, ActionType, LogonType
```

| Line | What it does |
|---|---|
| `DeviceName == MyDevice` | Keeps one VM. The table holds every student's machines |
| `in~ ("administrator", "guest")` | Keeps the two accounts that will be weak on purpose. `~` ignores upper and lower case |
| `ActionType == "LogonSuccess"` | Drops failed guesses, so the rule alerts on a break-in and not on every attempt |

I never sign in with either account, so any match on my VM should be an attacker.

### First run: the example VM, not mine

I first ran the query with the example device name from the lab guide. It returned 16 successful administrator logons.

![Results for the lab's example VM](images/01-vm-logon-query-example-device.png)

**None of these are from my VM.** The rows I can see are from June and August 2026, and my VM was created on 26 December. The run is still useful, because it shows what a real match looks like:

- `Network` means a logon over the network.
- `RemoteInteractive` means someone opened a Remote Desktop session. That is more serious, because they had a desktop to work with.

**What I learned:** check the device name and the dates before trusting a result. If a rule were saved with the wrong name, it would watch someone else's machine and stay silent about mine.

### Still to do

- [ ] Run the query with my own VM name. It should return 0 rows, because neither account is enabled yet
- [ ] Create the Sentinel rule
- [ ] Map the IP address, account and host, so the incident shows them

## Rule 2: successful MySQL login

`TODO`

## Credit

The queries come from the LOG(N) Pacific Cyber Range guided lab. I ran them, and Claude (AI) helped write these notes.
