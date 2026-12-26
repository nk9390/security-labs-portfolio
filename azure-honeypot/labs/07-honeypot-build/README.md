# Lab 7: building the honeypot VM

[Back to the honeypot project](../../README.md) · [Architecture](../../docs/architecture.md)

> **Status:** in progress. The VM is being built and has **not** been exposed as a honeypot. The VM's name is covered until the project ends, because it is a live machine.

I created the VM, confirmed that its activity reaches Microsoft Defender, and installed MySQL. Next, I need to record the firewall settings, turn on the MySQL log and send it to Azure.

All times are on 26 December 2026.

| Step | UTC | IST | Result |
|---|---|---|---|
| Deployment started | 06:12 | 11:42 | VM created |
| First record in Defender | 06:32 | 12:02 | `Onboarded` |
| Checked logon events | 06:53 | 12:23 | 0 rows |
| Checked process events | 06:53 | 12:23 | 116 rows |
| Limit inbound traffic to my IP | `TODO` | `TODO` | `TODO` |
| Opened the bait database script in MySQL Workbench | 07:01 | 12:31 | MySQL installed |
| Bait data loaded and counted | `TODO` | `TODO` | `TODO` |
| Turn on the MySQL general log | `TODO` | `TODO` | `TODO` |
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

## 4. Install MySQL and add bait data

I installed the Visual C++ package that MySQL needs, then MySQL and MySQL Workbench. The lab provides a script that builds a fake company database called `lnp_corp`.

| Table | Fake contents | Why it is there |
|---|---|---|
| `customers` | Names, emails, addresses | Looks like personal data worth stealing |
| `orders` | Purchases | Makes the database look used |
| `payments` | Masked card details | Looks like financial data |
| `credentials` | App logins | The most attractive target |

The script says it creates about 5,000 customers. **All of the data is fake.**

![The bait database script in MySQL Workbench](images/05-mysql-bait-script.png)

**Two things I noticed in the script**

- **It gives the trap away.** The first lines say it is for a honeypot. The file must be deleted from the VM before it is exposed.
- **It contains `DROP DATABASE`.** If it runs again with logging on, it will look like an attacker destroying data. That is a useful false positive to test my detection rule against.

**Checks still to run:**

```sql
USE lnp_corp;
SHOW TABLES;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM credentials;
SHOW VARIABLES LIKE 'general_log%';
SELECT @@datadir;
```

## Before exposing the VM

- [ ] Logs arrive from both Defender and MySQL
- [ ] Every rule has fired on my own test
- [ ] The setup script is deleted, and Downloads and the Recycle Bin are empty
- [ ] Workbench has no saved password or open script
- [ ] No real data or reused password is on the VM
- [ ] I know how to isolate the VM in Defender
- [ ] The exposure time is written down in UTC

## Next

- [ ] Limit inbound traffic to my IP
- [ ] Run the logon test and record the delay
- [x] Install MySQL
- [ ] Confirm the bait data and turn on the general log
- [ ] Send the MySQL log to Log Analytics

## Credit

The steps and the bait database script come from the LOG(N) Pacific Cyber Range guided lab. The checks, notes and mistakes are mine, written up with help from Claude (AI).
