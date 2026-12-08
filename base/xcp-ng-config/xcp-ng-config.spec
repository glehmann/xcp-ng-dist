Name:           xcp-ng-config
Version:        0
Release:        2.9%{?dist}

Summary:        XCP-ng configuration files
Group:          System Environment/Base
License:        GPL-2.0-or-later
URL:            https://github.com/xcp-ng-rpms/xcp-ng-config

Obsoletes:      xcp-ng-release < 8.99.0-0.8.ydi.17
# the presets of systemd, moved from xcp-ng-release-presets
Provides:       xs-presets = 1.4
Obsoletes:      xcp-ng-release-presets < 8.99.0-14
Requires(posttrans): systemd

# the keys signing the packages and the metadata of the repositories of the stages, ours and the upstream ones,
# signed again: the release key, of the releases, and the CI key, of the stages before them
Source0:        RPM-GPG-KEY-xcpng-release
Source1:        RPM-GPG-KEY-xcpng-ci
Source10:       89-default.preset
Source11:       99-xcpng-default-disable.preset

# the directory of the repository of the architecture: x86_64_v2's, as $basearch is x86_64 there
%ifarch aarch64
%global repo_arch aarch64
%else
%global repo_arch x86_64_v2
%endif

%description
XCP-ng configuration files

%install
# the units masked by symlinks to /dev/null, relative ones, which rpmbuild does not warn about, unlike absolute ones
# mask stunnel.service, we use only stunnel@xapi.service
install -d -m755 %{buildroot}%{_sysconfdir}/systemd/system
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/stunnel.service

# mask sshd.socket, we use only sshd.service: having both enabled makes them
# conflict, which prevents ssh from being reliably available at boot when
# configured in xapi
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/sshd.socket

# mask nbd-server.service: xapi requires nbd for nbd-client, and serves NBD itself, with xapi-nbd; the server of
# nbd, enabled as no preset disables it, fails at boot without exports
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/nbd-server.service

# mask systemd-sysupdate, for image-based updates: the host is updated by dnf, and it fails without transfer
# definitions; its reboot timer would reboot the host unattended
for unit in systemd-sysupdate.service systemd-sysupdate.timer systemd-sysupdate-reboot.service systemd-sysupdate-reboot.timer; do
    ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/$unit
done

install -D -m 644 %{SOURCE10} %{SOURCE11} -t %{buildroot}%{_prefix}/lib/systemd/system-preset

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

# Mask services installed by iptables-services
install -d -m 755 %{buildroot}%{_sysconfdir}/systemd/system
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/iptables.service
ln -s ../../../dev/null %{buildroot}%{_sysconfdir}/systemd/system/ip6tables.service

# a terminal the host does not know, like kitty's xterm-kitty or ghostty's xterm-ghostty, taken for xterm-256color,
# which they all emulate, rather than a dumb one for less, systemctl or vim
install -d -m 755 %{buildroot}%{_sysconfdir}/profile.d
cat > %{buildroot}%{_sysconfdir}/profile.d/xcp-ng-term.sh <<'EOF'
# This file will be overwritten on upgrade, do not modify
if [ -n "$TERM" ] && command -v tput >/dev/null && ! tput -T "$TERM" longname >/dev/null 2>&1; then
    export TERM=xterm-256color
fi
EOF

# Apply the presets once all the packages are installed. On the first installation, apply all of them, which also
# disables the units of the packages installed before this one. On an update, only enable units, not to disable those
# enabled by hand.
%post
if [ $1 -eq 1 ]; then
    mkdir -p %{_localstatedir}/lib/rpm-state/%{name}
    touch %{_localstatedir}/lib/rpm-state/%{name}/first-install
fi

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
%{_sysconfdir}/systemd/system/iptables.service
%{_sysconfdir}/systemd/system/ip6tables.service
%{_sysconfdir}/systemd/system/stunnel.service
%{_sysconfdir}/systemd/system/sshd.socket
%{_sysconfdir}/systemd/system/nbd-server.service
%{_sysconfdir}/systemd/system/systemd-sysupdate.service
%{_sysconfdir}/systemd/system/systemd-sysupdate.timer
%{_sysconfdir}/systemd/system/systemd-sysupdate-reboot.service
%{_sysconfdir}/systemd/system/systemd-sysupdate-reboot.timer
%config(noreplace) %{_sysconfdir}/systemd/journald.conf.d/90-custom.conf
%{_sysconfdir}/yum.repos.d/
%{_sysconfdir}/profile.d/xcp-ng-term.sh
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-release
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-ci
%{_prefix}/lib/systemd/
%{_prefix}/lib/dracut/dracut.conf.d/50-xcpng.conf
/var/log/journal/

%changelog
* Mon Dec 07 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 0-2.9
- Move the presets from xcp-ng-release-presets, with disable * after those of systemd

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
