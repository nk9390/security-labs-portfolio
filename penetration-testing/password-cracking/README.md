# Password cracking (lab exercise)

Cracking Linux password hashes with John the Ripper and hashcat, in my own Kali VM. Part of my VIT penetration testing coursework.

> **Lab only.** I created the accounts myself and gave them weak passwords on purpose. No real credentials are involved.

## What I did

1. Created test accounts (`testuser`, `johnuser`) with weak passwords.
2. Combined `/etc/passwd` and `/etc/shadow` with `unshadow`.
3. Cracked the hashes two ways, using the `rockyou` wordlist:
   - **John the Ripper** recovered `johnuser`'s password.
   - **hashcat** (mode 1800, sha512crypt) recovered another test hash.

## What I learned

- Modern Linux uses `sha512crypt` ($6$), which is salted and slow on purpose, so cracking depends on a good wordlist.
- A password in `rockyou.txt` falls in seconds; that is why length and uniqueness matter more than complexity rules.

## Credit

My own lab work. This README was written with help from Claude (AI).
