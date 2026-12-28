# Incident report: database ransom and remote access on an exposed server

| | |
|---|---|
| Analyst | Karthikey Nori |
| Report date | 28 December 2026 |
| System | `CORP-NA01-FS02`, a Windows 11 virtual machine running MySQL 8.0 |
| Exposed | 26 Dec 2026, about 17:22 IST (11:52 UTC) |
| Isolated | 28 Dec 2026, 10:24:01 IST (04:54:01 UTC) |
| Severity | High on a real server; all data here was fake |
| Report status | **Draft**, two recovery checks still open |

This was a planned honeypot in the LOG(N) Pacific Cyber Range. I weakened the server on purpose and opened it to the internet. The attackers were real. Claude (AI) ran many of the queries and drafted this report from the logs.

## Summary

- **The database was ransomed about two and a half hours after exposure.** A script signed in to MySQL with a weak `root` password, read 31 tables, deleted the databases and left a demand for 0.0172 bitcoin.
- **Windows was accessed about 11 hours after exposure.** Four IP addresses signed in as `administrator`. One opened a remote desktop session.
- **I found no sign of attacker tools, new accounts or startup entries on the server.** The remote desktop user appears to have been active for only about two minutes.
- **The server was isolated after about 41 hours,** then cleaned and hardened. The switched-off time is included in that figure.

## Timeline

| IST | UTC | What happened |
|---|---|---|
| 26 Dec, 17:22 | 11:52 | Server opened to the internet |
| 26 Dec, 19:50 | 14:20 | First successful MySQL login, from `64.89.163.139` |
| 26 Dec, 19:51 | 14:21 | Ransom note left, then 31 tables read |
| 26 Dec, 19:52 | 14:22 | Four databases dropped, including the attacker's own first copy of the note |
| 27 Dec, 04:23 | 26 Dec, 22:53 | First successful Windows login from the internet, from `194.180.48.161` |
| 27 Dec, 09:18 | 03:48 | Remote desktop session opened from `194.180.48.163` |
| 27 Dec, 12:19 | 06:49 | First post-breach evidence package collected |
| 28 Dec, 00:32 | 27 Dec, 19:02 | `administrator` locked after 11 guesses from `177.104.136.183` |
| 28 Dec, 03:24 | 27 Dec, 21:54 | Last attempt to create the ransom database |
| 28 Dec, 10:24 | 04:54 | Server isolated in Defender |
| 28 Dec, 10:49 | 05:19 | Remote MySQL `root` account and ransom database removed |

## What the attackers did

### MySQL

The attack took about two minutes, and its speed points to a script. `64.89.163.139`:

1. Signed in as the weak remote `root` account.
2. Created `RECOVER_YOUR_DATA` and wrote the ransom note **before** reading any data.
3. Ran `SELECT *` on 31 tables, starting with the fake `credentials`, `customers`, `orders` and `payments`.
4. Dropped `lnp_corp`, `sakila`, `world` and its own ransom database, then created the ransom note again.
5. Sent commands to clear the binary logs, which can help with recovery.
6. Removed the privileges of the remote `root` account and sent a `SHUTDOWN` command, which appears to have failed.

![Ransom note left in the database](images/ransom-note.png)

In total, **eight IP addresses signed in to MySQL**. Five of the later ones also tried to create the ransom database. They appear to have failed, because `root` had no privileges left by then.

The table contents were returned to the attacker's connection. The logs cannot show whether a copy was kept, as the note claims.

### Windows

- `194.180.48.149` and `194.180.49.143` failed 95 times between them, trying several common usernames.
- Both later signed in as `administrator`, along with `194.180.48.161` and `194.180.48.163`, which had no failed attempts. This **suggests** one group sharing a working password, but does not prove it.
- `194.180.48.163` opened a remote desktop session. The computer named itself `win-9oqlmtvsukc`.

| Check for the remote desktop session | Finding |
|---|---|
| Programs run | Normal first sign-in activity: Edge, OneDrive and Windows components |
| Time active | About two minutes, based on the session's idle time in the evidence package |
| New `.exe` or script files | Only OneDrive's own setup files |
| New startup entries | Only OneDrive |
| New accounts or group members | None found |
| Outbound connections | Only from Windows, Azure, Edge and OneDrive programs |

"None found" describes these logs. It does not prove that nothing else happened.

## Before and after comparison

I compared Defender's evidence packages from before the exposure and from 27 December.

| Item | Change | Assessment |
|---|---|---|
| Services | 24 more | Copies of per-user Windows services for the new session |
| Scheduled tasks | 12 more rows | OneDrive and Windows "SoftLanding" tasks |
| Startup entries | 1 more | OneDrive |
| Installed programs | None machine-wide | OneDrive was set up for `administrator` |
| Accounts and groups | No change | |
| Listening ports | 1 more (42050) | Program not identified; to be checked |

A second package from 28 December was collected but is not compared here.

## Where the attempts came from

Twenty outside IP addresses tried to sign in, and 12 succeeded. My own test logins are excluded.

![Map of login attempts by country](images/attack-map.png)

IP locations are approximate. They show where an address is registered or hosted, not where the attacker is.

## Did the detection rules work?

| Rule | Result |
|---|---|
| `Cyber-Defense-Final-MySQL` | An alert with this name was raised, covering activity from 26 Dec, 19:52 IST |
| `Cyber-Defense-Final-corp-na01-fs02` | An alert with this name was raised, covering activity from 27 Dec, 04:24 IST |

Other students' rules share the MySQL rule's name, so that alert still has to be confirmed as mine. Alert delay was not measured.

## Root cause

All of these were deliberate:

- The network rule `DANGER-allow-all-inbound` allowed any address to reach any port.
- MySQL had a remote `root` account with the password `root`.
- The Windows `administrator` account had a weak password, and Windows Firewall had been turned off, at least partly.

## Containment and recovery

| Action | Status |
|---|---|
| Server isolated in Defender | Done |
| Open network rule deleted, before releasing the server | Done |
| `administrator` deleted; `Guest` disabled and in no extra groups | Done |
| Windows Firewall on for all three profiles | Done |
| Remote MySQL `root` account and ransom database removed | Done |
| MySQL port 3306 limited to `127.0.0.1` | Done |
| Full malware scan | **Running, result to be added** |
| Fake data restored | **To do** |

![Firewall, accounts and MySQL after hardening](../labs/10-breach/images/20-hardening-checks.png)

MySQL's second port, 33060, still listens on all addresses. The network rules now block it from the internet.

## Recommendations

| Priority | Action |
|---|---|
| 1 | Never expose MySQL or remote desktop to the internet; use a VPN or Azure Bastion |
| 2 | Do not allow remote `root`; give each application its own limited account |
| 3 | Use strong passwords, multi-factor sign-in and account lockout |
| 4 | Keep tested backups away from the server |
| 5 | Alert on `DROP DATABASE` and on any outside MySQL login |
| 6 | On a real server, rebuild instead of cleaning, because an attacker had administrator access |

## Indicators

| Type | Value | Seen in |
|---|---|---|
| IP | `64.89.163.139` | MySQL ransom |
| IP | `64.89.163.80`, `.164`, `.165` | MySQL logins |
| IP | `185.242.3.65`, `.73`, `.78` | MySQL logins |
| IP | `213.209.159.115` | MySQL logins |
| IP | `194.180.48.149`, `.161`, `.163` | Windows logins |
| IP | `194.180.49.143` | Windows logins |
| Database | `RECOVER_YOUR_DATA` | MySQL |
| Computer name | `win-9oqlmtvsukc` | Remote desktop |
| Link | `hxxps://is[.]gd/mysql43` | Ransom note |
| Email | `ak+2ps84[@]onionmail[.]org` | Ransom note |
| Bitcoin address | `bc1qhz3y7c38hnhc5gdgkxkphzeer8sn36tmwjxqqu` | Ransom note |

All 20 addresses are in [attack-origins.csv](attack-origins.csv).

## MITRE ATT&CK

| Technique | Seen as |
|---|---|
| T1110 Brute Force | Password guessing on Windows |
| T1078 Valid Accounts | Logins with weak passwords |
| T1021.001 Remote Desktop Protocol | Session on 27 Dec |
| T1213 Data from Information Repositories | Reading every table |
| T1485 Data Destruction | Dropping databases |
| T1490 Inhibit System Recovery | Clearing the binary logs |

## Limits and corrections

- This was one server, exposed for a short time. The results do not describe all attacks.
- My first notes put the break-in at 16.5 hours. That was a time zone mistake, corrected here.
- On 28 Dec at about 10:16 IST I reset the `administrator` password, and at 10:19 I signed in as `administrator` through Bastion. That activity is mine.

## Queries used

- [MySQL logins](../queries/05-mysql-logins-since-exposure.kql)
- [MySQL commands](../queries/06-mysql-commands-since-exposure.kql)
- [Windows logons](../queries/07-vm-logons-since-exposure.kql)
