# Installer VM runbook

The reference of the [installer-vm skill](../SKILL.md). `uv run xcraft vm boot-iso --help` and `uv run xcraft vm --help`
document all the options.

## Sessions

A session directory, `.xcraft/vm/<arch>/` by default, holds:

| File | Content |
| --- | --- |
| `disk.qcow2` | The disk, 80 GiB, created when missing |
| `OVMF_VARS.fd` | The UEFI variables, which the installed host needs |
| `serial.log`, `serial.in` | The raw serial output, from the start, and the serial input |
| `install.log` | The log of the installer, on its virtual console, for `--unattended` |
| `qemu.log`, `session.json` | The diagnostics of QEMU, and the launch details |

The VM has 8 GiB of memory, 4 CPUs, KVM, UEFI, and SSH on localhost port 2222, or the next free one.
`uv run xcraft vm status` shows them. Use `--vm-dir <dir>` on `boot`, and before the subcommand of `vm`, for another
session. `vm start` keeps the options of `boot`, but those it is given, like `--memory`.

## Installation

```sh
uv run xcraft vm destroy                       # a previous VM: its firmware boots the installed host first
uv run xcraft vm boot-iso --unattended --fast  # builds the ISO, installs it, reports the result
uv run xcraft vm start                         # boots the installed disk, and returns
uv run xcraft vm wait                          # until the boot finished
uv run xcraft vm ssh                           # root, password xcp-ng
```

`--unattended` serves `unattended.xml`, at the top of the repository, to the installer: XCP-ng on sda, a local SR,
DHCP, the us keymap, root password `xcp-ng`, and SSH kept running. `--fast` changes it for a faster installation,
with the answers of `xcraft.toml`. `--answer` changes it too: `NAME=VALUE` sets the text of an element,
`NAME.ATTR=VALUE` an attribute, and `.ATTR=VALUE` an attribute of the root, like
`--answer system-snapshot.name=installed`. Keep the default NTP: `<ntp source="none"/>` makes the installer fail.

`boot` returns once the installer has asked to reboot. An installation takes about 2 minutes, and the boot of the
installed host about 40 seconds.

### Another ISO

`uv run xcraft vm boot-iso --iso <path> --unattended` installs an ISO built elsewhere, like one of the bitbake
prototype. For an ISO whose repository isn't signed with our keys, add
`--answer .gpgcheck=false --answer .repo-gpgcheck=false`.

- If its boot entry has `no-repo-gpgcheck` on the kernel command line, the installer refuses it with an answer file.
  Install a copy of the ISO where these bytes are replaced by as many spaces.
- If its installer doesn't write its log on hvc1, `boot` can't tell its result. The installation succeeded when
  `serial.log` ends with `reboot: Restarting system`.

## Changed packages on an installed host

```sh
uv run xcraft vm ssh-copy-id                       # once per installation
uv run xcraft repo --vm --upgrade <pkg>...         # development builds, upgraded on the VM
```

`repo --vm` upgrades the installed packages and installs those obsoleting one, then warns about those it couldn't
upgrade.

## Update from master

To check that a host installed from master updates to the packages of a branch:

```sh
git switch master
uv run xcraft vm destroy
uv run xcraft vm boot-iso --unattended --fast      # a host installed from master
uv run xcraft vm start
uv run xcraft vm wait
uv run xcraft vm ssh-copy-id
uv run xcraft vm ssh 'systemctl list-unit-files --state=enabled --no-legend' > /var/tmp/units-before.txt
git switch <branch>
uv run xcraft repo --vm --upgrade <pkg>...         # the packages the branch changes
uv run xcraft vm ssh 'systemctl list-unit-files --state=enabled --no-legend' > /var/tmp/units-after.txt
diff /var/tmp/units-before.txt /var/tmp/units-after.txt
```

Then check:

- the output of dnf: the packages upgraded, installed or obsoleted, and the errors of their scriptlets;
- `uv run xcraft vm ssh 'rpm -q <pkg>...; rpm -V <pkg>...'`: the versions of the branch, and their files intact. A
  warning of `repo` that the host still has a package installed instead of the built one means it wasn't upgraded;
- the units, enabled or not, as the diff shows;
- the next boot, with `uv run xcraft vm ssh systemctl reboot` and `uv run xcraft vm wait --reboot`, then the checks
  below.

## Checks of the installed host

```sh
uv run xcraft vm wait                    # --reboot after a reboot
uv run xcraft vm ssh 'journalctl -b -o short-monotonic --no-pager | grep -E "Started xsconsole|Reached target multi-user"'
uv run xcraft vm ssh 'systemd-analyze blame --no-pager | head'
uv run xcraft vm screenshot /var/tmp/console.png
```

- `vm wait` waits until ssh reaches the host, then until systemd finished the boot, which includes the initialization
  of xapi. It shows the state of systemd, the time of the boot and the failed units. `running` means no unit failed,
  and `degraded` that one did: `vm wait` then exits with 1. On a timeout, it saves the diagnostics in the session.
- `vm wait --reboot` skips the boot that the last `vm wait` saw. Without it, a wait right after a reboot can see the
  system going down. It fails when that boot keeps running for a minute, like after a reboot command that failed.
- `vm wait` fails on a panic on the serial console. The default GRUB entry of the host sends the console of Xen to VGA
  only, so a panic of the host doesn't reach it: check a screenshot then.
- The journal is persistent: `journalctl --list-boots` and `journalctl -b -1` show the previous boots.
- The first boot does more than the next ones, like xapi's first-boot setup: check it after each new installation.
- Check the console with screenshots: xsconsole on tty1, with nothing drawn over it.

## Snapshots and rollbacks

For a rollback test, `--answer system-snapshot.name=installed` snapshots the root and the EFI partition before the
first boot. xcp-ng-config ships the helpers, which `/usr/libexec/xcp-ng/README` documents:

```sh
uv run xcraft vm ssh /usr/libexec/xcp-ng/system-snapshot baseline   # a snapshot of the running host
uv run xcraft vm ssh /usr/libexec/xcp-ng/system-restore baseline    # restores it, then reboots
uv run xcraft vm wait --reboot                                       # the boot of the restored host
```

After a restore, check that the changes of the system and of the EFI partition are gone, that those of `/var/log`
remain, and that the snapshot can be restored again. A snapshot taken before the first boot runs the first-boot setup
again, and lacks what was configured after it, like the SSH key of `vm ssh-copy-id`.

The firmware keeps its boot order: to boot an attached ISO again, like for a rescue, pick the DVD in its menu. When a
broken GRUB configuration of the host leaves a GRUB prompt, boot the ISO from it:

```text
set root=(cd0)
set prefix=(cd0)/EFI/BOOT
configfile /EFI/BOOT/grub.cfg
```

## Driving the installer's UI

Only when the UI itself is under test:

```sh
uv run xcraft vm boot-iso                           # interactive installation
uv run xcraft vm console --wait 'Select Keymap' --timeout 90
uv run xcraft vm text --escape '\t\r'               # serial input: Tab, then Enter
uv run xcraft vm key ctrl alt f2                    # the diagnostic shell, on tty2
uv run xcraft vm text --physical --enter 'tail -60 /tmp/install-log'
uv run xcraft vm screenshot /var/tmp/installer.png
```

- `vm console` renders the current 80x24 screen of the serial output. Wait for the expected text, with a timeout,
  before sending input: a key sent to a busy screen can be lost.
- The rendered screen doesn't show which button has the focus. Check the last cursor move in `serial.log` before
  pressing Enter.
- The diagnostic shell takes physical keyboard input, `vm key` and `vm text --physical`, not serial input.

## Logs of a failed installation

Read first the log of the installer, which xcraft saves during an unattended installation, in `install.log` of the
session directory: it is the installer's `/tmp/install-log`, written as the installation goes. Then collect the other
logs before rebooting the VM:

```sh
uv run xcraft vm logs /var/tmp/installer-diagnostics    # serial and QEMU logs, launch details, screenshot
```

Only when `install.log` is missing or incomplete, like for an interactive installation, or an ISO whose installer
doesn't log on hvc1, or for another file of the installer, like its journal, retrieve it from the installer itself:
open the diagnostic shell with `vm key ctrl alt f2`, check its prompt in a screenshot, then:

```sh
uv run python .agents/skills/installer-vm/scripts/get-log.py --vm-dir .xcraft/vm/x86_64_v2 \
    --output /var/tmp/installer-diagnostics/install-log.txt
```

It types a Python command into the shell, which sends the file over `/dev/hvc0`, and checks its size and checksum.
`--guest-path` retrieves another file. Compress large files in the guest first, like
`gzip -c /tmp/install-log > /tmp/install-log.gz`. This works in the installer only: on an installed host, use
`vm ssh`. The logs can hold credentials: keep them local.
