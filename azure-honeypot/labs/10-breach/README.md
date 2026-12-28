# Lab 10: the breach

[Back to the honeypot project](../../README.md) · [Exposure log](../09-exposure/README.md) · [Detection rules](../05-detection-rules/README.md)

> **Status:** breached. The VM was opened to the internet on 26 Dec 2026 (~17:22 IST) and real attackers logged in overnight. The database was ransomed about two and a half hours after exposure. The VM was isolated on 28 December at 10:24 IST. It has since been cleaned and hardened. A full malware scan is running and the fake data still has to be restored.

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

## Phase 8: post-breach forensic capture

Before touching anything, I captured a post-breach snapshot of the machine so I'd have a clean before/after pair against the pre-breach package collected earlier. This freezes the evidence even if the box is later reset.

In Defender the VM now stands out as compromised: **High** risk, **Internet facing**, 31 active alerts across 22 cases, and two logged-on accounts over the last 30 days — my own `nori` admin (from setup) and `administrator`, the account the attackers brute-forced.

![Device inventory — one internet-facing, high-risk host](images/02-device-inventory.png)

![Device overview — risk High, internet facing, 31 active alerts](images/03-device-overview.png)

The snapshot was taken from the device page: **Assets → Devices → corp-na01-fs02 → `...` → Collect investigation package**, tagged with a comment so it's easy to tell apart from the pre-breach one.

![Collect investigation package](images/04-collect-package.png)

It then queues in the **Action center**, where it can be downloaded once collection finishes. Taken ~19 hours after the VM was first exposed. (The acting account's tenant ID is redacted below.)

![Action center — package collection submitted](images/05-package-pending.png)

With the forensic package in hand, the next step is to isolate the VM so the attackers are cut off while the investigation and clean-up run.

## Update, 28 Dec 2026: the database was hit first

Checked at about 08:45 IST on 28 December. Times are IST unless marked UTC. The screenshots show IST, except the ransom timeline, which is in UTC.

### Time from exposure to break-in

The network was opened at about 17:22 IST (11:52 UTC) on 26 December.

| Event | IST | UTC | After exposure |
|---|---|---|---|
| First successful MySQL login | 26 Dec, 19:50 | 26 Dec, 14:20 | about 2 h 28 min |
| Fake database `lnp_corp` deleted | 26 Dec, 19:52 | 26 Dec, 14:22 | about 2 h 30 min |
| First successful Windows login from the internet | 27 Dec, 04:23 | 26 Dec, 22:53 | about 11 h |
| First remote desktop session | 27 Dec, 09:18 | 27 Dec, 03:48 | about 16 h |

### The ransom attack

`64.89.163.139` signed in as the weak `root` account and did the following in about two minutes:

1. Created a database called `RECOVER_YOUR_DATA` and left a ransom note in it.
2. Ran `SELECT *` on all four tables in the fake `lnp_corp` database: `credentials`, `customers`, `orders` and `payments`.
3. Deleted `lnp_corp` and the two MySQL sample databases, `sakila` and `world`.
4. Left the ransom note again, sent commands to clear the binary logs, then sent commands to remove the `root` account's privileges and shut MySQL down. The shutdown seems to have failed: the attacker connected again five seconds later, and the connection numbers carried on without a reset.

The note asked for 0.0172 bitcoin within 48 hours. Nothing was paid and the attacker was not contacted. The page linked in the note was opened to record it as evidence. All the data was fake. The logs show the tables being read, but they cannot show whether a copy was kept.

I filtered the logged commands down to `DROP DATABASE`. Four databases were deleted in about one second, from 14:22:12 to 14:22:13 UTC, which points to a script and not someone typing. The fourth, `recover_your_data`, was the attacker's own ransom database, which was then created again.

![Four databases dropped in about one second](images/11-databases-dropped.png)

Five more IP addresses later sent the same `CREATE DATABASE` command. **Correction:** I first wrote that they created the database, but this log records commands, not whether they worked. Both times the first attacker created it, a `COMMIT` and a ransom note followed. Nothing followed any of the later six attempts, so they appear to have failed. The permissions check below supports this: the remote `root` account had no privileges left.

![Ransom timeline in UTC](images/08-ransom-timeline.png)

### MySQL logins

Eight outside IP addresses signed in as `root`:

![Successful MySQL logins by IP](images/07-mysql-logins.png)

### New since the last check

Between 27 December, 12:45 IST and the time of this check:

- **MySQL:** `185.242.3.73` came back at 21:03 on 27 December. `64.89.163.164` (00:48) and `64.89.163.165` (03:23) signed in for the first time on 28 December. All three tried to create `RECOVER_YOUR_DATA` again, probably without success.
- **Windows:** two new IP addresses guessed the `administrator` password 13 times, and all 13 failed.

![New Windows password guesses](images/06-new-windows-guesses.png)

### Windows logins

![Windows logons for the weakened accounts](images/09-windows-logons.png)

`194.180.48.163` opened a remote desktop session at 09:18 on 27 December. A first look at the programs run by `administrator` covered 30 of 41 program names and showed only normal Windows sign-in activity. The full list still has to be reviewed.

### Did the rules fire?

Yes. Alerts named after both of my rules were raised for this VM:

| Alert | First activity (IST) |
|---|---|
| `Cyber-Defense-Final-MySQL` | 26 Dec, 19:52 |
| `Cyber-Defense-Final-corp-na01-fs02` | 27 Dec, 04:24 |

Other students' rules share the MySQL rule's name, so I still need to open that alert and confirm it came from mine.

![Alerts for the VM](images/10-alerts.png)

### AI log analysis

[Prompts and results](ai-log-analysis.md)

### Queries

- [MySQL logins since exposure](../../queries/05-mysql-logins-since-exposure.kql)
- [MySQL commands since exposure](../../queries/06-mysql-commands-since-exposure.kql)
- [Windows logons since exposure](../../queries/07-vm-logons-since-exposure.kql)

They are based on the lab's queries. I changed the device name and exposure time, and fixed how failed MySQL logins are matched, because MySQL reuses connection IDs after a restart.

## Phase 8: inside the VM, then isolation

Before isolating the VM, I signed in through Bastion to record what was left.

**The ransom note.** Only the attacker's database and MySQL's own `sys` schema were listed. `lnp_corp`, `sakila` and `world` were gone.

![Ransom note in the database](images/12-ransom-note.png)

The note links to a page with payment instructions and more threats:

![Page linked from the ransom note](images/13-ransom-page.png)

**The remote `root` account.** `GRANT USAGE` means it can sign in but has no privileges, so the attacker's `REVOKE` worked.

![Remote root has no privileges](images/14-root-grants.png)

**Local accounts.** No unexpected accounts were listed. The password change in this screenshot was **mine**, made at about 10:16 IST on 28 December.

![Local accounts on the VM](images/15-local-accounts.png)

**Isolation.** I collected a second post-breach package at 09:48 IST, then isolated the VM.

| | IST | UTC |
|---|---|---|
| Exposed | 26 Dec, about 17:22 | 26 Dec, about 11:52 |
| Isolated | 28 Dec, 10:24:01 | 28 Dec, 04:54:01 |

That is about 41 hours from exposure to isolation, including the time the VM was switched off.

![Isolation applied](images/16-isolation.png)

## Phase 9: clean-up and hardening (28 Dec)

| Step | Result |
|---|---|
| Open network rule deleted before releasing the VM from isolation | Done |
| `administrator` deleted, `Guest` disabled | Done |
| Windows Firewall on for Domain, Private and Public | Done |
| Remote MySQL `root` account and ransom database removed | Done, about 10:49 IST |
| `bind-address = 127.0.0.1` set and MySQL restarted | Done |
| Full malware scan | Started about 11:00 IST, result to be added |
| Fake data restored | To do |

![Only the default network rules are left](images/17-network-closed.png)

Deleting a connection in MySQL Workbench only removes a shortcut. This check showed the remote `root` account was still there:

![Remote root still present](images/18-mysql-users-before.png)

After removing it and the ransom database:

![MySQL after clean-up](images/19-mysql-cleaned.png)

Final checks. MySQL's main port, 3306, now accepts connections only from the VM itself:

![Firewall, accounts and listening ports](images/20-hardening-checks.png)

The guide says to delete the `bind-address` line. I set it to `127.0.0.1` instead, because without that line MySQL 8.0 listens on every address. Claude (AI) made this change and ran these final checks through my browser.

## Phase 10: report

- [Incident report](../../reports/incident-report.md) ([PDF](../../reports/incident-report.pdf)), currently a draft

## Still to do

- [x] Record the exact first successful login time, for the delay between exposure and breach
- [x] Review the Windows session (processes, files, new accounts)
- [x] Check whether MySQL and the fake data were touched
- [x] Capture the post-breach investigation package
- [x] Isolate the VM
- [ ] Restore the fake data and record the malware scan result
- [ ] Review and finalise the incident report

## Credit

The lab is the LOG(N) Pacific Cyber Range guided project. The attacker activity is real, from the open internet. Claude (AI) ran the queries and wrote these notes.
