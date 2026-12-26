Name:           xcp-ng-config
Version:        0
Release:        3.2.1%{?dist}

Summary:        XCP-ng configuration files
Group:          System Environment/Base
License:        GPL-2.0-or-later
URL:            https://github.com/xcp-ng-rpms/xcp-ng-config

Obsoletes:      xcp-ng-release < 8.99.0-0.8.ydi.17
# the presets of systemd, moved from xcp-ng-release-presets
Provides:       xs-presets = 1.4
Obsoletes:      xcp-ng-release-presets < 8.99.0-14
Requires(posttrans): systemd
# the configuration of the host, moved from xcp-ng-release-config, which xapi and xcp-ng-deps still require
Provides:       xcp-ng-release-config = 8.99.0-14
Obsoletes:      xcp-ng-release-config < 8.99.0-14
BuildRequires:  systemd-rpm-macros
Requires:       grep sed coreutils systemd
Requires:       logrotate
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
Requires(post): grep sed

# the keys signing the packages and the metadata of the repositories of the stages, ours and the upstream ones,
# signed again: the release key, of the releases, and the CI key, of the stages before them
Source0:        RPM-GPG-KEY-xcpng-release
Source1:        RPM-GPG-KEY-xcpng-ci
Source10:       89-default.preset
Source11:       99-xcpng-default-disable.preset
# the presets of almalinux-release, which xcp-ng-release replaces
Source12:       90-default.preset
# the files of xcp-ng-release-config, branded, named after their directory when their own name is not unique
Source20:       dhclient.d-xs.sh
Source21:       logrotate.d-drbd
Source22:       logrotate.d-xcp-http-nbd-servers
Source23:       logrotate.d-xenserver
Source24:       blacklist-vfunc-drivers.conf
Source25:       bonding.conf
Source26:       mptbase.conf
Source27:       motd.xs
Source28:       history.sh
Source29:       xcp-ng-prompt.sh
Source30:       profile.d-xs.sh
Source31:       90-dom0.conf
Source32:       90-net.conf
Source33:       91-net-ipv6.conf
Source34:       chrony-wait.service.d-override.conf
Source35:       fcoe.service.d-local.conf
Source36:       lldpad.service.d-local.conf
Source37:       openvswitch.service.d-local.conf
Source38:       portreserve.service.d-local.conf
Source39:       vm.slice
Source40:       30-memory.rules
Source41:       56-block-scsi-generic.rules
Source42:       99-bridge.rules
Source43:       bfs-interfaces
Source44:       fcoe_driver
Source45:       iscsi-bfs-dhcp
Source46:       move-kernel-messages
Source47:       set-printk-console
Source48:       xen-cmdline
Source49:       curlrc
Source50:       wgetrc
Source51:       update-issue
Source52:       iscsi-bfs-dhcp.service
Source53:       move-kernel-messages.service
Source54:       syslog.target
Source55:       update-issue.service
Source56:       xs-fcoe.service

# the directory of the repository of the architecture: x86_64_v2's, as $basearch is x86_64 there
%ifarch aarch64
%global repo_arch aarch64
%else
%global repo_arch x86_64_v2
%endif

%description
XCP-ng configuration files

%install
# Install the files with their modes in the archive of xcp-ng-release, like xcp-ng-release-config: %files makes the
# scripts executable. Executable in the build root, their shebangs would be changed, or refused, by brp-mangle-shebangs.
cd %{_sourcedir}
install -D -m 644 dhclient.d-xs.sh %{buildroot}%{_sysconfdir}/dhcp/dhclient.d/xs.sh
for f in drbd xcp-http-nbd-servers xenserver; do
    install -D -m 644 logrotate.d-$f %{buildroot}%{_sysconfdir}/logrotate.d/$f
done
install -D -m 644 blacklist-vfunc-drivers.conf bonding.conf mptbase.conf -t %{buildroot}%{_sysconfdir}/modprobe.d
install -D -m 644 motd.xs -t %{buildroot}%{_sysconfdir}
install -D -m 644 history.sh xcp-ng-prompt.sh -t %{buildroot}%{_sysconfdir}/profile.d
install -D -m 644 profile.d-xs.sh %{buildroot}%{_sysconfdir}/profile.d/xs.sh
install -D -m 644 90-dom0.conf 90-net.conf 91-net-ipv6.conf -t %{buildroot}%{_sysconfdir}/sysctl.d
install -D -m 644 chrony-wait.service.d-override.conf \
    %{buildroot}%{_sysconfdir}/systemd/system/chrony-wait.service.d/override.conf
for unit in fcoe lldpad openvswitch portreserve; do
    install -D -m 644 $unit.service.d-local.conf %{buildroot}%{_sysconfdir}/systemd/system/$unit.service.d/local.conf
done
install -D -m 644 vm.slice -t %{buildroot}%{_sysconfdir}/systemd/system
install -D -m 644 30-memory.rules 56-block-scsi-generic.rules 99-bridge.rules -t %{buildroot}%{_sysconfdir}/udev/rules.d
install -D -m 755 bfs-interfaces move-kernel-messages set-printk-console -t %{buildroot}/opt/xensource/libexec
install -D -m 644 fcoe_driver iscsi-bfs-dhcp xen-cmdline -t %{buildroot}/opt/xensource/libexec
install -D -m 644 curlrc %{buildroot}/root/.curlrc
install -D -m 644 wgetrc %{buildroot}/root/.wgetrc
install -D -m 644 update-issue -t %{buildroot}/sbin
install -D -m 644 iscsi-bfs-dhcp.service move-kernel-messages.service syslog.target update-issue.service \
    xs-fcoe.service -t %{buildroot}%{_unitdir}
cd -

# Prevent spawning gettys on tty1 and tty2
# Not getty@tty1 and getty@tty2, whose masks a full preset-all removes: the presets disable getty@.service instead.
mkdir -p %{buildroot}%{_sysconfdir}/systemd/system
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/autovt@tty1.service
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/autovt@tty2.service

# HACK avoid overriding system setting with a broken one
sed -i '/^kernel.core_pattern=/ s/^/#/' %{buildroot}%{_sysconfdir}/sysctl.d/90-dom0.conf

install -D -m 644 %{SOURCE10} %{SOURCE11} %{SOURCE12} -t %{buildroot}%{_prefix}/lib/systemd/system-preset

# enable persistent systemd journal
install -d -m755 %{buildroot}/var/log/journal

# journald config overrides
install -d -m755 %{buildroot}%{_prefix}/lib/systemd/journald.conf.d
# no upstream file in Alma 10.0
cat > %{buildroot}%{_prefix}/lib/systemd/journald.conf.d/00-xcpng.conf <<'EOF'
[Journal]
# allow use of 3G of the 3.3G log filesystem (default was 10%)
SystemMaxUse=3G
EOF
# Show the status of the units at boot, like XCP-ng 8.3: the quiet of the kernel command line hides it but for
# failures, and the screen showed a blinking cursor until xsconsole.
install -d -m755 %{buildroot}%{_prefix}/lib/systemd/system.conf.d
cat > %{buildroot}%{_prefix}/lib/systemd/system.conf.d/50-xcpng.conf <<'EOF'
[Manager]
ShowStatus=yes
EOF

# Start chronyd once the management network is up. Started before, it could not resolve its servers, nor get those
# of DHCP: it only synchronized the clock at its next try, half a minute later, and xapi waits for it.
install -d -m755 %{buildroot}%{_prefix}/lib/systemd/system/chronyd.service.d
cat > %{buildroot}%{_prefix}/lib/systemd/system/chronyd.service.d/50-xcpng.conf <<'EOF'
[Unit]
Wants=network-online.target
After=network-online.target
EOF

# place for users to set their own overrides
install -d -m755 %{buildroot}%{_sysconfdir}/systemd/journald.conf.d
cat > %{buildroot}%{_sysconfdir}/systemd/journald.conf.d/90-custom.conf <<'EOF'
# This file is reserved for user customisation, preserved on upgrade
EOF

install -d -m 755 %{buildroot}%{_sysconfdir}/pki/rpm-gpg
install -m 644 %{SOURCE0} %{SOURCE1} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/

# Add xcp-ng repo.  The [repo-id] has to match XAPI updater.py plugin.
# The releases, of the release bucket, enabled; the stages before them, of the main bucket, disabled, for the testers
# to enable one, like 8.3's: testing, then ci, then incoming, of each push of master
install -d -m 755 %{buildroot}%{_sysconfdir}/yum.repos.d
echo '# This file will be overwritten on upgrade, do not modify' > %{buildroot}%{_sysconfdir}/yum.repos.d/xcp-ng.repo
for stage in base testing ci incoming; do
    case $stage in
        base) url=https://91.98.220.14:8444/repos/9.0/release enabled=1 key=release ;;
        *) url=https://91.98.220.14/repos/9.0/$stage enabled=0 key=ci ;;
    esac
    cat >> %{buildroot}%{_sysconfdir}/yum.repos.d/xcp-ng.repo <<EOF

[xcp-ng-$stage]
name=XCP-ng 9 proto $stage
baseurl=$url/latest/base/%{repo_arch}/
enabled=$enabled
priority=1
failovermethod=priority
skip_if_unavailable=False
# all its packages, the upstream ones too, and its metadata, signed by the key of the stage
gpgkey=file://%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-$key
gpgcheck=1
repo_gpgcheck=1
EOF
done

# the keymap and font of the host in the initrds, rather than all of them, which AlmaLinux's 01-dist.conf asks for, so
# that they need no rebuild when they change: dracut builds them ~5 s faster in a VM, and they are 2 MB smaller
install -d -m 755 %{buildroot}%{_prefix}/lib/dracut/dracut.conf.d
echo 'i18n_install_all="no"' > %{buildroot}%{_prefix}/lib/dracut/dracut.conf.d/50-xcpng.conf

# Permit ssh root login
install -d -m 700 %{buildroot}%{_sysconfdir}/ssh/sshd_config.d
# "30" sorts before Alma 10.0's "40" and leaves room for overriding
cat > %{buildroot}%{_sysconfdir}/ssh/sshd_config.d/30-xcpng.conf <<'EOF'
# This file will be overwritten on upgrade, do not modify
PermitRootLogin yes
EOF
cat > %{buildroot}%{_sysconfdir}/ssh/sshd_config.d/00-custom.conf <<'EOF'
# This file is reserved for user customisation, preserved on upgrade
EOF

# a terminal the host does not know, like kitty's xterm-kitty or ghostty's xterm-ghostty, taken for xterm-256color,
# which they all emulate, rather than a dumb one for less, systemctl or vim. Its name puts it first in profile.d, so that
# the scripts that read TERM, like xcp-ng-prompt.sh, colorls.sh and lang.sh, see the new value. Only the types of xterm
# and the terminals known to emulate it change: another terminal unknown to the host, like a serial console, may not
# handle the escape codes of xterm.
install -d -m 755 %{buildroot}%{_sysconfdir}/profile.d
cat > %{buildroot}%{_sysconfdir}/profile.d/00-xcp-ng-term.sh <<'EOF'
# This file will be overwritten on upgrade, do not modify
case "$TERM" in
    xterm-*|wezterm|contour|rio)
        if command -v tput >/dev/null && ! tput -T "$TERM" longname >/dev/null 2>&1; then
            export TERM=xterm-256color
        fi
        ;;
esac
EOF

# Apply the presets once all the packages are installed. On the first installation, apply all of them, to disable the
# units enabled before then:
# - systemd applies all the presets when it is installed, before ours exist;
# - the packages installed before this one apply their presets without ours;
# - some packages enable their units in their scriptlets, whatever the presets say.
# On an update, only enable units, not to disable those enabled by hand.
%post
if [ $1 -eq 1 ]; then
    mkdir -p %{_localstatedir}/lib/rpm-state/%{name}
    touch %{_localstatedir}/lib/rpm-state/%{name}/first-install
fi
%systemd_post move-kernel-messages.service
%systemd_post update-issue.service
%systemd_post xs-fcoe.service
%systemd_post vm.slice

# Add myhostname to the hosts line of nsswitch.conf if it is not there already.
# This needs to be kept until the next upgrade-only release after 8.0.
grep -q '^hosts:.*myhostname' %{_sysconfdir}/nsswitch.conf || sed -i 's/^hosts:.*/\0 myhostname/' %{_sysconfdir}/nsswitch.conf

# Add ntp configuration to /etc/sysconfig/network which is written
# normally by the installer.
# This needs to be kept until the next upgrade-only release after 8.0.
grep -q '^NTPSERVERARGS=' %{_sysconfdir}/sysconfig/network || echo 'NTPSERVERARGS="iburst prefer"' >> %{_sysconfdir}/sysconfig/network

%preun
%systemd_preun move-kernel-messages.service
%systemd_preun update-issue.service
%systemd_preun xs-fcoe.service
%systemd_preun vm.slice

%postun
%systemd_postun move-kernel-messages.service
%systemd_postun update-issue.service
%systemd_postun xs-fcoe.service
%systemd_postun vm.slice


%posttrans
if [ -e %{_localstatedir}/lib/rpm-state/%{name}/first-install ]; then
    systemctl preset-all || :
    rm -rf %{_localstatedir}/lib/rpm-state/%{name}
else
    systemctl preset-all --preset-mode=enable-only || :
fi


%files
%config(noreplace) %{_sysconfdir}/ssh/sshd_config.d/00-custom.conf
%config %{_sysconfdir}/ssh/sshd_config.d/30-xcpng.conf
%config(noreplace) %{_sysconfdir}/systemd/journald.conf.d/90-custom.conf
%{_sysconfdir}/yum.repos.d/
%{_sysconfdir}/profile.d/00-xcp-ng-term.sh
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-release
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-ci
%{_prefix}/lib/systemd/
%{_prefix}/lib/dracut/dracut.conf.d/50-xcpng.conf
/var/log/journal/

# the files of xcp-ng-release-config
%defattr(0644,root,root,0755)
%config(noreplace) %{_sysconfdir}/modprobe.d/*.conf
%config(noreplace) %{_sysconfdir}/motd.xs
# the scripts of profile.d one by one, rather than *.sh, which would list 00-xcp-ng-term.sh again
%config(noreplace) %{_sysconfdir}/profile.d/history.sh
%config(noreplace) %{_sysconfdir}/profile.d/xcp-ng-prompt.sh
%config(noreplace) %{_sysconfdir}/profile.d/xs.sh
%config(noreplace) %{_sysconfdir}/sysctl.d/*.conf
%{_sysconfdir}/logrotate.d/*
%{_sysconfdir}/udev/rules.d/*.rules
%{_sysconfdir}/systemd/system/*
# XCP-ng 8.3: we don't ship the xenserver.conf file
# If more useful files were added since in xapi.conf.d, re-enable this.
#%%{_sysconfdir}/xapi.conf.d/*.conf
# %%{_unitdir}/* is already listed above, in %%{_prefix}/lib/systemd/
%attr(0755,-,-) /sbin/update-issue
%attr(0755,-,-) /opt/xensource/libexec/xen-cmdline
%attr(0755,-,-) /opt/xensource/libexec/bfs-interfaces
%attr(0755,-,-) /opt/xensource/libexec/iscsi-bfs-dhcp
%attr(0755,-,-) /opt/xensource/libexec/fcoe_driver
%attr(0755,-,-) %{_sysconfdir}/dhcp/dhclient.d/xs.sh

# kernel logging to VT2
%attr(0755,-,-) /opt/xensource/libexec/move-kernel-messages
%attr(0755,-,-) /opt/xensource/libexec/set-printk-console

# harden ciphers / TLS version used by curl/wget
/root/.curlrc
/root/.wgetrc


%changelog
* Sat Dec 26 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-3.2.1
- Set TERM for the unknown terminals before the other scripts of profile.d, like the prompt
- Set TERM to xterm-256color only for the unknown types of xterm and the terminals that emulate it

* Tue Dec 22 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-3.2
- Disable xs-fcoe and the units of FCoE

* Sun Dec 13 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-3.1
- Merge 0-3 of xcp-ng-rpms, its gln/presets, as the bitbake prototype has it: ship the presets of AlmaLinux 10
  in 90-default.preset, with only what differs from them in 89-default.preset, enable iptables.service again,
  and disable iscsi-starter and iscsi-onboot
- Still disable getty@.service, which the presets of systemd enable
- Edit the arguments in xs_settings with xen-cmdline, then run update-grub

* Mon Dec 07 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-3
- Move the presets from xcp-ng-release-presets, with disable * after those of systemd
- Drop the masks of stunnel.service and sshd.socket, which disable * covers
- Ship the presets of AlmaLinux 10, and only what differs from them in ours
- Disable iscsi-starter and iscsi-onboot

* Mon Dec 07 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.9
- Move the presets from xcp-ng-release-presets, with disable * after those of systemd
- Drop the masks of stunnel.service, sshd.socket, nbd-server.service, systemd-sysupdate, iptables.service and
  ip6tables.service, which disable * covers
- Don't enable iptables.service in the presets, nor disable arptables.service: disable * covers them
- Move the configuration from xcp-ng-release-config
- Require grep, in %%post, rather than patch
- Mask the units by relative symlinks
- Disable getty@.service, rather than mask getty@tty1 and getty@tty2
- Start chronyd once the network is online

* Mon Dec 07 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.8
- Show the status of the units at boot, which the quiet of the boot entries hid but for failures

* Sun Dec 06 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.7
- The keymap and font of the host in the initrds, rather than all of them: dracut builds them faster

* Sat Dec 05 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.6
- Mask systemd-sysupdate and systemd-sysupdate-reboot, for image-based updates, which fail without transfer
  definitions, and could reboot the host unattended

* Sun Nov 29 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.5
- Take a terminal the host does not know, like kitty's or ghostty's, for xterm-256color, rather than a dumb one

* Sun Nov 29 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.4
- Mask the units by relative symlinks to /dev/null, which rpmbuild does not warn about

* Fri Nov 27 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.3
- The repositories of all the stages: the releases, of the release bucket, enabled, and testing, ci and incoming
  disabled, each checked with the key of its stage, the release key or the CI key, its packages and metadata

* Fri Nov 27 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.2
- Mask nbd-server.service, which fails at boot without exports: xapi serves NBD with xapi-nbd

* Fri Nov 27 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.1
- Merge 0-2 of xcp-ng-rpms: stunnel.service and sshd.socket masked in /etc/systemd/system, where systemd looks for
  them, rather than in /usr/etc/systemd/system, and packaged
- Fix the day of the 0-2 changelog entry, Web, which rpm rejects

* Wed Nov 25 2026 Yann Dirson <yann.dirson@vates.tech> - 0-2
- mask stunnel.service
- mask sshd.socket

* Wed Nov 25 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-1.2
- The repository of the architecture of the host, aarch64's too, rather than x86_64_v2's

* Wed Nov 11 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-1.1
- The repository of xcp-ng-dist, https://91.98.220.14/repos/9.0/incoming/latest/base/x86_64_v2/
- List the keys of the packages in the repository, still not checked as not all signed

* Mon Nov 09 2026 Yann Dirson <yann.dirson@vates.tech> - 0-1
- Initial release
- Enable persistent systemd journal with suitably large size, enable user overrides
- Ship xcp-ng.repo, previously in xcp-ng-release
- Permit ssh root login
- Disable iptables.service
