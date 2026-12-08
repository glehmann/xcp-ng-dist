---
name: installer-vm
description: Install XCP-ng in a disposable QEMU VM with xcraft boot, boot and check the installed host, drive the installer's UI, and collect logs. Use when testing changes of the installer, the ISO or the packages of a host, when testing an ISO built elsewhere, or when diagnosing a failed installation or boot.
---

# Installer VM

`xcraft boot` installs the ISO in a VM; `xcraft vm` controls it. Each VM is a session directory,
`.xcraft/vm/<arch>/` by default, with its disk, UEFI variables, sockets and logs. The
[runbook](references/runbook.md) has the commands, the checks and the pitfalls.

## Workflow

1. **Check the existing VM** with `uv run xcraft vm status`. To install again, remove it first with
   `uv run xcraft vm destroy`: its firmware would boot the previous installation.
2. **Install unattended**, unless the installer's UI is under test: `uv run xcraft boot --unattended --fast`. It
   builds the ISO of the checkout, installs it, and reports the installer's success or failure.
3. **Boot the installed host** with `uv run xcraft vm start`, and log in with `uv run xcraft vm ssh`, as root, with the
   password `xcp-ng`.
4. **Check it:** the boot finished, no unit failed, and the change works. Take a screenshot to check the console.
5. **Iterate on packages** without reinstalling: `uv run xcraft repo --vm --upgrade <pkg>...`. Reinstall to test a
   first installation. To check that a host installed from master updates, follow "Update from master" in the runbook.
6. **Stop the VM** when done, with `uv run xcraft vm stop`: it takes 8 GiB of memory.

On a failure, read `install.log` of the session first, then collect the other logs before rebooting or reinstalling,
as the runbook explains. Report what you checked, the paths of the logs, and the cause found, if any.
