# Lab 7: building the honeypot VM

[Back to the honeypot project](../../README.md) · [Architecture](../../docs/architecture.md)

> **Status:** in progress. The VM is being built and has **not** been exposed as a honeypot. The VM's name is covered until the project ends, because it is a live machine.

I created the VM and confirmed that its activity reaches Microsoft Defender. Next, I need to lock the firewall, install MySQL and send its logs to Azure.

All times are on 26 December 2026.

| Step | UTC | IST | Result |
|---|---|---|---|
| Deployment started | 06:12 | 11:42 | VM created |
| First record in Defender | 06:32 | 12:02 | `Onboarded` |
| Checked logon events | 06:53 | 12:23 | 0 rows |
| Checked process events | 06:53 | 12:23 | 116 rows |
| Limit inbound traffic to my IP | `TODO` | `TODO` | `TODO` |
| Install MySQL and turn on its log | `TODO` | `TODO` | `TODO` |
| Send MySQL logs to Log Analytics | `TODO` | `TODO` | `TODO` |

## 1. Create the VM

I used a name that looks like an ordinary company machine, so it does not reveal that this is a honeypot. The name is longer than 15 characters, and Windows shortened it. My queries have to match the short version.

![VM deployment complete](images/01-vm-deployed.png)

## 2. Confirm Defender is connected

```kql
DeviceInfo
| where TimeGenerated > ago(1d)
| where DeviceName startswith "YOUR-VM"
| project TimeGenerated, DeviceName, OSPlatform, OnboardingStatus
| order by TimeGenerated desc
```

Four records came back, all marked `Onboarded`. The first arrived about 20 minutes after the deployment started.

![Defender shows the VM as onboarded](images/02-defender-onboarded.png)

**My mistake:** I first searched for the wrong name and left out two letters. The query returned 53,071 events from other machines, some of them months old. My VM was only created that day, so the dates showed that the results were not mine.

## 3. Check that logs are arriving

I looked for logon events and found none:

```kql
DeviceLogonEvents
| where TimeGenerated > ago(1d)
| where DeviceName startswith "YOUR-VM"
| summarize Attempts = count() by ActionType, RemoteIP
| order by Attempts desc
```

![No logon events yet](images/03-no-logon-events-yet.png)

An empty result does not prove that nobody tried to log in. My own logon was missing too, so I checked whether any other data was arriving:

```kql
DeviceProcessEvents
| where TimeGenerated > ago(1d)
| where DeviceName startswith "YOUR-VM"
| summarize Rows = count(), LastLog = max(TimeGenerated)
```

![Process events are arriving](images/04-process-events-arriving.png)

There were 116 process events, the latest about four minutes old. The sensor is working. The likely reason for the missing logon is that I logged in before Defender was connected.

**How I will test that:** disconnect, enter one wrong password, log in correctly, and check that both events appear.

## Next

- [ ] Limit inbound traffic to my IP
- [ ] Run the logon test and record the delay
- [ ] Install MySQL with fake data and turn on the general log
- [ ] Send the MySQL log to Log Analytics
