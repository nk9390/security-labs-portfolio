# Lab 9: weaken and expose the honeypot

[Back to the honeypot project](../../README.md) · [Detection rules](../05-detection-rules/README.md)

> **Status:** in progress. The VM is being weakened but is **still closed to the internet**.

The order matters. Both detection rules had to be enabled first, and the "before" evidence has to be collected before the network is opened. All times are on 26 December 2026.

| Step | UTC | IST | Status |
|---|---|---|---|
| Both detection rules enabled | 10:58 | 16:28 | Done |
| Weak MySQL account created | 11:37 | 17:07 | Done |
| Weak Windows accounts and Remote Desktop access | `TODO` | `TODO` | `TODO` |
| Setup files deleted from the VM | `TODO` | `TODO` | `TODO` |
| Pre-breach investigation package downloaded | `TODO` | `TODO` | `TODO` |
| Windows Firewall turned off | `TODO` | `TODO` | `TODO` |
| **VM opened to the internet** | `TODO` | `TODO` | `TODO` |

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

## Credit

The steps come from the LOG(N) Pacific Cyber Range guided lab. I carry them out, and Claude (AI) helps check them and write these notes.
