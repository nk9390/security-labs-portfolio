# Lab 7: building the honeypot VM

[Back to the honeypot project](../../README.md) · [Architecture](../../docs/architecture.md)

> **Status:** built, with Defender and MySQL logs arriving. The VM has **not** been exposed as a honeypot yet. The VM's name is covered until the project ends, because it is a live machine.

The first VM was deleted by the range's automation while MySQL was being set up. Sections 1 to 4 describe that VM. [Section 5](#5-the-vm-was-deleted) explains what happened, and section 6 onwards covers the replacement.

All times are on 26 December 2026.

**First VM (deleted)**

| Step | UTC | IST | Result |
|---|---|---|---|
| Deployment started | 06:12 | 11:42 | VM created |
| First record in Defender | 06:32 | 12:02 | `Onboarded` |
| Checked logon events | 06:53 | 12:23 | 0 rows |
| Checked process events | 06:53 | 12:23 | 116 rows |
| Opened the bait database script in MySQL Workbench | 07:01 | 12:31 | MySQL installed |
| Both VMs in my resource group deleted | 07:05 | 12:35 | Deleted by `azure-mgmt-compute` |

**Replacement VM (current)**

| Step | UTC | IST | Result |
|---|---|---|---|
| Deployment started | 07:21 | 12:51 | VM created |
| Own network security group attached | 07:24 | 12:54 | Internet traffic denied by default |
| Defender onboarding script run | 07:30 | 13:00 | Successful |
| First record in Defender | 07:30 | 13:00 | `Onboarded` |
| MySQL log collection rule created | 07:31 | 13:01 | Deployed |
| Bait data loaded and counted | 07:51 | 13:21 | 1,000 customers, 341 credentials |
| MySQL general log turned on | 07:51 | 13:21 | Test login and queries recorded |
| MySQL logs seen in Log Analytics | 07:58 | 13:28 | 6 test entries, all from this VM |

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

The script's notes say it creates about 5,000 customers, but the current version is set to 1,000. **All of the data is fake.**

![The bait database script in MySQL Workbench](images/05-mysql-bait-script.png)

**Two things I noticed in the script**

- **It gives the trap away.** The first lines say it is for a honeypot. The file must be deleted from the VM before it is exposed.
- **It contains `DROP DATABASE`.** If it runs again with logging on, it will look like an attacker destroying data. That is a useful false positive to test my detection rule against.

**Checks I had planned** (the results for the new VM are in section 9):

```sql
USE lnp_corp;
SHOW TABLES;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM credentials;
SHOW VARIABLES LIKE 'general_log%';
SELECT @@datadir;
```

## 5. The VM was deleted

At 07:05 UTC the VM disappeared. The Azure activity log showed that two VMs were deleted at the same moment by `azure-mgmt-compute`, not by my account.

![Activity log showing both VMs deleted](images/06-old-vms-deleted.png)

**Likely cause:** the range allows one VM per student. Its script checks each resource group and deletes every VM if it finds more than one. I had an old test VM as well as the honeypot. The activity log does not state the reason, but the rule matches what happened.

**What I learned:** read the platform rules before building, and check the activity log before guessing. The disk was gone too, so everything on it had to be rebuilt.

## 6. Rebuild with inbound traffic blocked

The replacement went into the same shared network. That network's own rules allow all inbound traffic, because the range is meant for attack practice. A new VM with a public IP is therefore reachable from the internet as soon as it starts. Mine was open for a few minutes before this was noticed.

The fix was a separate network security group on the VM's own network interface. Traffic has to pass both groups, so the default `DenyAllInBound` rule blocks the internet. The shared group was not changed. I connect through Azure Bastion, which still works because it comes from inside the virtual network.

![Inbound rules on the VM's own security group](images/07-own-nsg-deny-inbound.png)

## 7. Connect the new VM to Defender

The Defender service was stopped on the new VM, so the lab's onboarding script was run as administrator.

![Defender onboarding succeeded](images/08-defender-onboarding-script.png)

The script reports success on the VM itself. The real check is whether the VM appears in `DeviceInfo`. Four records were there when I queried a few minutes later.

![The new VM in Defender](images/11-new-vm-onboarded.png)

## 8. Collect the MySQL log

A data collection rule tells the Azure Monitor Agent which file to read and where to send it.

| Setting | Value |
|---|---|
| Source | Custom text log |
| File | `C:\ProgramData\MySQL\MySQL Server 8.0\Data\mysql_general.log` |
| Table | `MySQLAudit_CL` |
| Record delimiter | Timestamp, ISO 8601 |
| Destination | `LAW-Cyber-Range` |

The delimiter is a timestamp because a long SQL query can cover several lines. Splitting on each new line would break one query into several records.

![Data collection rule settings](images/09-log-collection-rule.png)

Creating the rule also installs the agent on the VM. It showed `Provisioning succeeded` within a few minutes. That proves the agent is installed, not that logs are arriving. The log file only exists once MySQL is running.

![Azure Monitor Agent installed](images/10-monitor-agent-installed.png)

## 9. MySQL and bait data on the new VM

MySQL Server 8.0.45 and Workbench were installed with the `Full` setup type. Both installers were checked for a valid Microsoft or Oracle signature first. The bait script then loaded these rows:

| Table | Rows |
|---|---|
| `customers` | 1,000 |
| `orders` | 1,964 |
| `payments` | 1,964 |
| `credentials` | 341 |

![Row counts after loading the bait data](images/12-bait-data-loaded.png)

The data was loaded **before** logging was turned on, so thousands of setup queries did not fill the log.

## 10. Turn on the MySQL log

MySQL does not record logins and queries by default. The lab's `my.ini` file turns the general log on and sets a fixed file name, so the collection rule can find it.

**One change to the lab's file:** it named three other log files after the instructor's lab machine. Anyone who got into MySQL could read those names and guess it was a lab, so they now use this VM's name.

![The general log is on](images/13-general-log-on.png)

The `Lost connection` message is expected, because MySQL had just been restarted.

To test the log, one login was made to fail on purpose, followed by a real login and two queries:

![Test entries in the MySQL log](images/14-mysql-log-entries.png)

**Worth knowing for the detection rule:** a failed login writes two `Connect` lines with the same connection number. The first looks like a normal login, and only the second says `Access denied`. A rule that counts every `Connect` line as a success would be wrong.

## 11. Confirm the MySQL logs reach Azure

```kql
MySQLAudit_CL
| where TimeGenerated > ago(1h)
| extend VM = tostring(split(_ResourceId, "/")[-1])
| where VM =~ "YOUR-VM"
| where RawData has_any ("Connect", "Query")
| project TimeGenerated, VM, RawData
| order by TimeGenerated desc
```

![MySQL log entries in Azure](images/15-mysql-logs-in-azure.png)

The table was empty for the first few minutes. About seven minutes after the test, all six entries were there: two lines for the failed login, one for the real login and three queries.

Every student's MySQL logs share this table, so the VM filter matters. Without it, rows from someone else's machine could look like proof that mine is working.

## Before exposing the VM

- [x] Logs arrive from both Defender and MySQL
- [ ] Every rule has fired on my own test
- [ ] The setup script is deleted, and Downloads and the Recycle Bin are empty
- [ ] Workbench has no saved password or open script
- [ ] No real data or reused password is on the VM
- [ ] I know how to isolate the VM in Defender
- [ ] The exposure time is written down in UTC

## Next

- [x] Block inbound internet traffic
- [x] Confirm the new VM in Defender
- [ ] Run the logon test and record the delay
- [x] Install MySQL on the new VM
- [x] Confirm the bait data and turn on the general log
- [x] Create the MySQL log collection rule
- [x] Confirm MySQL logs arrive in Log Analytics

## Credit

The steps and the bait database script come from the LOG(N) Pacific Cyber Range guided lab. I built the first VM myself. For the replacement, Claude (AI) carried out most of the setup in my browser at my request, and it helped write these notes.
