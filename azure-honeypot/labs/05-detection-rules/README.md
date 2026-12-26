# Lab 5: detection rules

[Back to the honeypot project](../../README.md) · [How the VM was built](../07-honeypot-build/README.md)

> **Status:** both rules are enabled. The VM is still closed to the internet, so neither has raised an alert yet.

The rules are written **before** the VM is opened, so that the first real break-in raises an alert.

| Rule | Data source | Alerts on | Status |
|---|---|---|---|
| VM logon | `DeviceLogonEvents` | A successful logon as `administrator` or `guest` | **Enabled** |
| MySQL login | `MySQLAudit_CL` | A successful MySQL login from outside the VM | **Enabled** |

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

### Second run: my VM

![No results for my VM](images/02-vm-logon-query-my-vm.png)

With my own VM name, the query returned 0 rows. That is the clean baseline: neither account is enabled yet, so nobody can have signed in with them. From here on, any row needs investigating.

An empty result alone does not prove the query works. The first run shows that the same query does find real logons.

### The rule

| Setting | Value | Why |
|---|---|---|
| Runs every | 10 minutes | A break-in is noticed soon after it is logged |
| Looks back | 10 minutes | The lab's value. A logon that is logged late could be missed |
| Threshold | More than 0 results | One successful logon is enough |
| After an alert | Stops for 1 day | Avoids a new alert for every logon |
| Incidents | On, similar alerts grouped for 7 days | Keeps one break-in in one incident |

![VM logon rule settings](images/03-vm-logon-rule-settings.png)

**My mistake:** I first saved the rule with the lab's example device in the query and my deleted VM in the name. It looked healthy in the list, but it would never have alerted on my VM. Checking the saved query caught it.

## Rule 2: successful MySQL login

MySQL writes two lines for a failed login, and the first looks like a success. The query collects the connection number of every `Access denied` line, then ignores the matching first line.

```kql
let MyDevice = "YOUR-VM";
let MyTimeframe = ago(7d);
let FailedConnections =
    MySQLAudit_CL
    | where TimeGenerated > MyTimeframe
    | extend RawData = replace_string(RawData, "\t", " ")
    | extend DeviceName = tostring(split(_ResourceId, "/")[-1])
    | where DeviceName == MyDevice
    | where RawData has "Access denied"
    | extend ConnectionId = extract(@"^\S+\s+(\d+)\s+Connect", 1, RawData)
    | distinct ConnectionId;
MySQLAudit_CL
| where TimeGenerated > MyTimeframe
| extend RawData = replace_string(RawData, "\t", " ")
| extend DeviceName = tostring(split(_ResourceId, "/")[-1])
| where DeviceName == MyDevice
| where RawData has "Connect"
| extend ConnectionId = extract(@"^\S+\s+(\d+)\s+Connect", 1, RawData)
| where isnotempty(ConnectionId)
| extend ActionType =
    case(
        RawData has "Access denied", "LogonFailure",
        ConnectionId in (FailedConnections), "Ignore",
        "LogonSuccess"
    )
| where ActionType != "Ignore"
| extend Username = replace_string(tostring(split(tostring(split(RawData,"@")[0]), " ")[-1]), "'", "")
| extend IpAddress = replace_string(tostring(split(split(RawData,"@")[1], " ")[0]), "'", "")
| where ActionType == "LogonSuccess"
| where IpAddress !in ("localhost", "127.0.0.1", "::1")
| project TimeGenerated, DeviceName, Username, IpAddress, ActionType, RawData
| order by TimeGenerated desc
```

Two lines were added to the lab's query:

- **`IpAddress !in (...)`** ignores logins from the VM itself. I will sign in to MySQL while weakening it. Without this line, my own login would raise the alert, and the rule would then stop for a day and could miss the attacker.
- **`isnotempty(ConnectionId)`** skips lines that only contain the word "Connect" and are not logins.

### Test

A test version with the same logic was run against the login lines created while building the VM:

![MySQL login query test](images/04-mysql-login-query-test.png)

The failed login was not counted as a success, and my own login was recognised but would not raise an alert. An outside login has not been tested yet, because the VM is still closed.

### The rule

It uses the same schedule and incident settings as the VM logon rule.

![MySQL rule settings](images/05-mysql-rule-settings.png)

## Known limits

- **Only successful logins raise an alert.** Failed guesses are kept in the logs, but they do not create incidents.
- **Late logs could be missed.** Both rules check the last 10 minutes. When the log was first set up, MySQL entries took about seven minutes to appear.
- **Neither rule has fired on a real event yet.** The queries were tested, but the full path from login to incident will first be proven after the VM is opened.

## Next

- [x] Create both rules
- [ ] Check that both are still enabled just before the VM is opened
- [ ] Record the time of the first incident

## Credit

The queries come from the LOG(N) Pacific Cyber Range guided lab. I ran the VM logon query and created both rules. Claude (AI) adjusted and tested the MySQL query and helped write these notes.
