---
name: installer-vm
description: Install XCP-ng in a disposable QEMU VM with xcraft vm boot-iso, boot and check the installed host, drive the installer's UI, and collect logs. Use when testing changes of the installer, the ISO or the packages of a host, when testing an ISO built elsewhere, or when diagnosing a failed installation or boot.
---

# Installer VM

`xcraft vm boot-iso` installs the ISO in a VM; the other commands of `xcraft vm` control it. Each VM is a session
directory, `.xcraft/vm/<arch>/` by default, with its disk, UEFI variables, sockets and logs. The
[runbook](references/runbook.md) has the commands, the checks and the pitfalls.

## Workflow

1. **Check the existing VM** with `uv run xcraft vm status`. To install again, remove it first with
   `uv run xcraft vm destroy`: its firmware would boot the previous installation.
2. **Install unattended**, unless the installer's UI is under test: `uv run xcraft vm boot-iso --unattended --fast`. It
   builds the ISO of the checkout, installs it, and reports the installer's success or failure.
3. **Boot the installed host** with `uv run xcraft vm start`, which returns once QEMU runs, then wait for its boot
   with `uv run xcraft vm wait`. Log in with `uv run xcraft vm ssh`, as root, with the password `xcp-ng`.
4. **Check it:** `vm wait` shows whether the boot finished and which units failed, and exits with 1 if one did. Check
   that the change works, and take a screenshot to check the console.
5. **Iterate on packages** without reinstalling: `uv run xcraft repo --vm --upgrade <pkg>...`. Reinstall to test a
   first installation. To check that a host installed from master updates, follow "Update from master" in the runbook.
6. **Stop the VM** when done, with `uv run xcraft vm stop`: it takes 8 GiB of memory. It shuts the host down cleanly,
   with the ACPI power button. `--force` stops it at once, like a power cut.

**Never poll the VM by hand**, with loops around ssh, the serial log or screenshots: they miss the end of the boot.
After `vm start`, run `uv run xcraft vm wait`. After a reboot, like `systemctl reboot` or the restoration of a snapshot,
run `uv run xcraft vm wait --reboot`: ssh may still reach the system going down.

On a failure, read `install.log` of the session first, then collect the other logs before rebooting or reinstalling,
as the runbook explains. Report what you checked, the paths of the logs, and the cause found, if any.
