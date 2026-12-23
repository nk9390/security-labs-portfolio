# Lab 1: Azure VM setup

[Back to the honeypot project](../../README.md)

> **Status:** practice VM only. No logging, detection rules or attack data yet.

I created a Windows 11 virtual machine in the LOG(N) Pacific Cyber Range, connected to it, and checked its settings from inside Windows. This is preparation for a honeypot project, where I plan to measure how long an attack takes to show up as an alert.

**Date:** 23 December 2026

## The machine

| Setting | Value |
|---|---|
| Name | `Nori-honeypot-test` |
| Region | East US 2, zone 2 (the settings screenshot shows zone 1; the running VM is in zone 2) |
| Size | Standard D2als v6 (2 vCPUs, 4 GiB memory) |
| Image | Windows 11 Pro, version 25H2, x64 Gen2 |
| Security type | Trusted launch |
| Network | Existing shared range network and subnet |
| Private IP | `10.3.0.55` |
| Subnet mask | `255.255.248.0` (/21) |
| Gateway | `10.3.0.1` |
| Inbound rule at creation | RDP (3389) from any address |

The public IP, subscription ID and account identifiers are covered in the screenshots.

## Steps

### 1. Choose the settings

I used my own student resource group, so everything belonging to this VM can be managed and deleted together.

![VM settings](images/01-vm-settings.png)

### 2. Set the inbound rule

I allowed RDP while creating the VM. Azure warns that this option lets every IP address reach the port.

![RDP inbound rule with Azure's warning](images/02-rdp-inbound-rule.png)

### 3. Deploy

The first attempt failed with an authorization error (see [Problems](#problems-and-what-they-showed)). The next deployment completed.

![Deployment complete](images/03-deployment-complete.png)

### 4. Check the VM in Azure

![VM overview](images/04-vm-overview.png)

### 5. Connect and check from inside Windows

I signed in through Azure Bastion, which gives a remote session in the browser. I then ran two commands in PowerShell:

```powershell
Get-ComputerInfo
ipconfig
```

![Get-ComputerInfo output](images/05-computer-info.png)

![ipconfig output](images/06-ipconfig.png)

The private IP in `ipconfig` matches the one in the Azure portal.

## Problems and what they showed

| What happened | What it means |
|---|---|
| The first deployment failed: no permission for `Microsoft.Network/virtualNetworks/write` | The deployment tried to change the shared network. My account can place a VM on that network but cannot edit it, which is least privilege working as intended. |
| Azure showed the VM agent as "Not Ready" just after creation | The screenshot was taken soon after the VM started. The agent needs to be ready before extensions such as log collection can be installed, so I need to check it again. |
| `Get-ComputerInfo` reported "Windows 10 Pro" on a Windows 11 VM | Windows 11 can still report the older product name in this field. The build number (26100) and display version (25H2) identify it as Windows 11. |
| The computer name became `Nori-honeypot-t` | Windows shortened the name to 15 characters. Detection queries may need to match the short name, not the Azure name. |

## Security review

- **RDP was open to every address.** For a normal server, I would allow only my own IP or use Bastion without a public port.
- **The name gives it away.** A real honeypot should not have "honeypot" in its name, because an attacker who gets in can see it.
- **Exposure should come last.** Logging and detection rules need to be working before a port is opened, or early attacks are missed.

## Next steps

- [ ] Restrict RDP on this practice VM
- [ ] Confirm the VM agent is ready
- [ ] Send logs to Microsoft Sentinel
- [ ] Write detection rules and test them with my own logins
- [ ] Build a separate honeypot VM, following the range's rules

## Credit

Done in the LOG(N) Pacific Cyber Range as part of its guided training.
