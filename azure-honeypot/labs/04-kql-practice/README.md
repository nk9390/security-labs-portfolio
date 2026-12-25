# KQL practice: searching logs in Log Analytics and Defender

[Back to the honeypot project](../../README.md) · [All queries](queries.kql)

> **Status:** practice on the shared training range. These logs come from the range's machines, not from my honeypot, which is not built yet.

I used Kusto Query Language (KQL) to find sign-ins, VM starts and failed logons, first in Azure Log Analytics and then in Microsoft Defender. I need these skills to write the honeypot's detection rules and to investigate what happens on it.

**Dates:** 23 and 25 December 2026 · **Workspace:** `LAW-Cyber-Range`

## What I found

| Question | Table | Result |
|---|---|---|
| When did a user sign in, and from where? | `SigninLogs` | 2 sign-ins in 24 hours |
| Who started a VM? | `AzureActivity` | A list of successful start actions |
| Which logons failed? | `DeviceLogonEvents` | One IP address made 7 of the 13 attempts visible in the screenshot, all as `administrator` |
| How many IP addresses are behind the failed logons? | `DeviceLogonEvents` | 680 failures in one day, grouped into 53 rows by IP address |
| What happened on `vm-final-hacer`? | `DeviceLogonEvents` | 13,689 events, from 10 to 12 June 2026 |
| Which columns can I use? | `DeviceLogonEvents` | 58 columns |

Names, email addresses, account IDs, other members' IP addresses and other members' VM names are covered in the screenshots.

## Queries

### 1. Find a user's sign-ins

```kql
SigninLogs
| where UserPrincipalName contains "USER-NAME"
| project TimeGenerated, UserPrincipalName, UserDisplayName,
          City = LocationDetails.city,
          Country = LocationDetails.countryOrRegion
```

`where` keeps matching rows and `project` chooses the columns. `LocationDetails` holds several values, so `.city` takes one of them out.

This table records Microsoft Entra ID (cloud account) sign-ins, not logons to a VM. The query does not filter on the result, so failed sign-ins would appear too.

![Sign-in query in Log Analytics](images/01-signin-query.png)

![Two sign-in results with personal details covered](images/02-signin-results.png)

### 2. Find who started a VM

```kql
AzureActivity
| where OperationNameValue == "MICROSOFT.COMPUTE/VIRTUALMACHINES/START/ACTION"
| where ActivityStatusValue == "Success"
| project TimeGenerated, OperationNameValue, Caller, CallerIpAddress, ActivityStatusValue
```

![VM start events with callers covered](images/03-vm-start-events.png)

**Correction to my first notes:** I had labelled this "successful login into VM". It shows who **turned a VM on** in Azure. Logging in to the machine is a different event, recorded in `DeviceLogonEvents` with `ActionType == "LogonSuccess"`. That query is number 6 in [queries.kql](queries.kql), and I have not run it yet.

### 3. Find failed logons

```kql
DeviceLogonEvents
| where ActionType == "LogonFailed"
| project TimeGenerated, DeviceName, AccountName, RemoteIP, ActionType
```

![Failed logons with VM names covered](images/04-failed-logons.png)

`106.75.167.254` appears 7 times in the 13 visible rows, always against the same machine and the `administrator` account, usually about two minutes apart. That pattern looks like automated password guessing. These rows alone do not show whether it ever succeeded.

### 4. Run the same search in Defender

Defender's Advanced hunting page can query the same workspace. It also drew a timeline of the results, which made the peak on 22 December easy to see.

![Failed logons on a timeline in Defender](images/05-defender-advanced-hunting.png)

### 5. Look at one machine

```kql
DeviceLogonEvents
| where TimeGenerated > ago(720d)
| where DeviceName == "vm-final-hacer"
| project TimeGenerated, AccountName, DeviceName, RemoteIP
```

I first set the dates with the time picker (2 January 2025 to 23 December 2026), then put the time filter in the query. Both returned 13,689 events.

![One machine, dates set in the time picker](images/06-one-device.png)

![The same machine, time filter in the query](images/07-time-filter-in-query.png)

### 6. Find the right column

The schema panel lists the tables. Opening one shows its columns and how long its data is kept: 730 days for `SigninLogs` here.

![Schema panel for SigninLogs](images/08-schema-panel.png)

`getschema` gives the same kind of information as a query result, including each column's type.

```kql
DeviceLogonEvents
| getschema
```

![Columns and types from getschema](images/09-getschema.png)

### 7. Count failed logons for each IP address

*25 December 2026*

I built this query one step at a time. First I kept only the failures from the last day:

```kql
DeviceLogonEvents
| where TimeGenerated > ago(1d)
| where ActionType == "LogonFailed"
```

This returned 680 rows. The timeline peaks at about 112 around midnight on 25 December.

![680 failed logons in one day](images/10-failed-last-day.png)

That is too many to read one by one, so I grouped them by where they came from:

```kql
DeviceLogonEvents
| where TimeGenerated > ago(1d)
| where ActionType == "LogonFailed"
| summarize Attempts = count() by RemoteIP
```

![Failed logons grouped into 53 rows](images/11-failed-by-ip.png)

The 680 rows became 53. `106.75.167.254` made 79 attempts. It is the same address that stood out on 23 December, so it was still trying two days later.

**My mistake:** I first wrote `Attempts = int`. `int` is a data type, so it does not count anything. `count()` is the function that counts rows.

**Grouping or filtering?** `summarize ... by RemoteIP` shows who is making attempts. `where RemoteIP == "..."` shows what one address did. I group first to find an address worth checking, then filter on it.

The results are not sorted yet, so I cannot say which address made the most attempts.

## Where the logs are

| Source | Example tables | Records |
|---|---|---|
| Azure and Entra ID | `SigninLogs`, `AuditLogs`, `AzureActivity` | Cloud sign-ins and changes to Azure resources |
| Defender for Endpoint | `DeviceLogonEvents`, `DeviceProcessEvents`, `DeviceNetworkEvents`, `DeviceFileEvents`, `DeviceRegistryEvents` | Activity on machines |
| Microsoft 365 | `EmailEvents`, `UrlClickEvents` | Email and link activity |
| Custom logs | Names ending in `_CL` | Logs I send myself, such as MySQL for the honeypot |

## What I learned

- **`ago()` has no unit for months or years.** The largest is days, so two years is about `ago(730d)`.
- **The table decides what the answer means.** `AzureActivity`, `SigninLogs` and `DeviceLogonEvents` can all look like "logins", but they record different things.
- **KQL suits this better than Excel.** An Excel sheet stops at 1,048,576 rows. KQL searched the workspace and returned 13,689 events in about 5 to 9 seconds.
- **Failed logons can show `LogonType` as `Network`.** A rule that checks only `RemoteInteractive` could miss them.
- **The display limit is not the full answer.** Log Analytics was set to show 1,000 results and Defender 100,000, so I should count with `summarize` and not by looking at rows.

## Next steps

- [ ] Run the successful logon query (number 6)
- [x] Count failed logons for each IP address with `summarize`
- [ ] Sort the counts to find the most active address
- [ ] Find IP addresses with several failures followed by a success
- [ ] Use these queries to build and test the honeypot's Sentinel rules

## Textbook followed

[KQL notes: beginner to industry level (PDF, 26 pages)](../../references/kql-notes-beginner-to-industry.pdf)

These are the study notes I am working through. They cover the basics, security tables, detection queries, common errors and practice questions. They were written with Claude (AI) as a study aid, and their example queries have not all been tested in a live workspace. The queries and findings on this page are from my own lab session.

## Credit

Done in the LOG(N) Pacific Cyber Range as part of its guided training.
