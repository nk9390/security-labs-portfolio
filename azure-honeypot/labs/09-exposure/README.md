# Lab 9: weaken and expose the honeypot

[Back to the honeypot project](../../README.md) · [Detection rules](../05-detection-rules/README.md)

> **Status:** the network was opened on 26 December 2026. The VM's name and address stay covered while it is live.

The order matters. Both detection rules had to be enabled first, and the "before" evidence has to be collected before the network is opened. All times are on 26 December 2026.

| Step | UTC | IST | Status |
|---|---|---|---|
| Both detection rules enabled | 10:58 | 16:28 | Done |
| Windows accounts and security policy weakened, `gpupdate` run | 11:08 to 11:22 | 16:38 to 16:52 | Done |
| Weak MySQL account created | 11:37 | 17:07 | Done |
| Pre-breach investigation package requested | 11:40 | 17:10 | Submitted |
| **Network security group opened to the internet** | between 11:52 and 11:53 | between 17:22 and 17:23 | **Open** |
| Windows Firewall turned off on all profiles | `TODO` | `TODO` | Public profile still on when checked |
| Setup files deleted from the VM | `TODO` | `TODO` | `TODO` |

## 1. Weak MySQL account

```sql
CREATE USER 'root'@'%' IDENTIFIED BY 'root';
GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;
FLUSH PRIVILEGES;
```

| Line | What it does |
|---|---|
| `'root'@'%'` | Creates a second root account that can sign in from any address |
| `IDENTIFIED BY 'root'` | Gives it one of the first passwords an attacker will try |
| `GRANT ALL PRIVILEGES` | Lets it read, change and delete everything |

![Weak MySQL account created](images/01-mysql-weak-root.png)

The original `root@localhost` account keeps its strong password, so I can still sign in from the VM if an attacker changes the weak one.

**This is only safe because the VM is a honeypot with fake data.** Never do this on a real server.

## 2. Open the network

One inbound rule on the VM's own security group allows any source to reach any port. Priority 100 is checked first, so it overrides the default `DenyAllInBound` rule. The shared range security group was not changed.

![Inbound rule open to the internet](images/02-nsg-open.png)

Windows has its own firewall as well. When I checked just after opening the network, it was off for the Domain and Private profiles but still on for **Public**, which is the profile this VM uses. All three have to be off.

## 3. Confirm the pipeline before the real breach

Before leaving the VM to real attackers, I tested the exposure myself from my own laptop with a **wrong** password over RDP, so my own rule would not fire.

Two failed sign-ins arrived in `DeviceLogonEvents` within a minute, from my own public IP (covered here):

![Failed RDP logons reaching Defender](images/03-pipeline-confirmed.png)

| What this proves | |
|---|---|
| The VM is reachable from the internet | The attempt came from an outside public IP |
| RDP is open | The connection reached the logon stage |
| Logging works end to end | VM to Defender in under a minute |
| The rule is correct | A failed logon did **not** raise an alert |

**For the report:** that source IP is mine, from this test. It must be excluded when the real attacker traffic is analysed, so my own test is not counted as an intrusion.

## Alerts that are not the attacker

| Alert | Time (UTC) | Cause |
|---|---|---|
| Startup entry written to a Run key | 07:32 | The Visual C++ installer, during my own setup |

Attackers use the same startup entries to stay on a machine, so this has to be ruled out before the investigation starts.

## Credit

The steps come from the LOG(N) Pacific Cyber Range guided lab. I carry them out, and Claude (AI) helps check them and write these notes.
