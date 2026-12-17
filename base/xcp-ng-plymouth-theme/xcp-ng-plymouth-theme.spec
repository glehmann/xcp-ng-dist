Summary:        A plymouth theme for XCP-ng
Name:           xcp-ng-plymouth-theme
Version:        1.1.0
Release:        5.3%{?dist}
License:        GPLv2+
Group:          System Environment/Base
URL:            https://github.com/xcp-ng/xcp-ng-plymouth-theme
Source0:        https://github.com/xcp-ng/xcp-ng-plymouth-theme/archive/v%{version}/xcp-ng-plymouth-theme-%{version}.tar.gz
# The full logo of XCP-ng, white, without its baseline, from the marketing assets of Vates
# (https://vates.tech/en/about-vates/marketing-assets-and-brand-guidelines), on the color of its background, Spatial
# Blue, 400 pixels high
Source1:        logo.png
Patch0:         0001-Draw-the-logo-centered-at-its-size.patch

BuildArch:      noarch
Requires:       plymouth, plymouth-plugin-script, plymouth-graphics-libs

%define themedir     %{_datadir}/plymouth/themes/xcp-ng
%define plymouthconf %{_sysconfdir}/plymouth/plymouthd.conf

%description
The %{name} package contains the XCP-ng theme for plymouth.

%prep
%autosetup -p1 -n %{name} -C

%install

install -m 755 -d %{buildroot}/%{themedir}
install -m 755 -p -D xcp-ng.plymouth xcp-ng.script -t %{buildroot}/%{themedir}
install -m 755 -p -D %{SOURCE1} progress_bar.png progress_box.png -t %{buildroot}/%{themedir}

# the theme of the next initrds, built right after by the installer, or at the next kernel update, rather than one more
# dracut run here
%post
/usr/sbin/plymouth-set-default-theme xcp-ng

%postun
if [ $1 -eq 0 ]; then
    if grep -q "^Theme *= *xcp-ng *$" "%{plymouthconf}"; then
        /usr/sbin/plymouth-set-default-theme text
    fi
fi

%triggerin -- plymouth

if grep -q "^ShowDelay *=" "%{plymouthconf}"; then
    sed -i 's/^ShowDelay *=.*/ShowDelay = 0/' %{plymouthconf}
else
    echo ShowDelay = 0 >> %{plymouthconf}
fi

# the framebuffer at once, rather than after the 8 s plymouth waits for a DRM device, which dom0 under Xen does not
# have; not 0, which plymouthd aborts on
if grep -q "^DeviceTimeout *=" "%{plymouthconf}"; then
    sed -i 's/^DeviceTimeout *=.*/DeviceTimeout = 0.5/' %{plymouthconf}
else
    echo DeviceTimeout = 0.5 >> %{plymouthconf}
fi

%triggerpostun -- xcp-ng-plymouth-theme <= 1.0.0-2
# Workaround broken postun that would set theme to text when the package is updated
/usr/sbin/plymouth-set-default-theme xcp-ng

%files
%{themedir}/xcp-ng.plymouth
%{themedir}/xcp-ng.script
%{themedir}/logo.png
%{themedir}/progress_bar.png
%{themedir}/progress_box.png

%changelog
* Thu Dec 17 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 1.1.0-5.3
- Draw the current logo of XCP-ng centered at its size, rather than an image of 640x480 stretched to the screen
- Draw the progress bar halfway between the logo and the bottom of the screen

* Mon Dec 07 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 1.1.0-5.2
- The splash on the framebuffer after 0.5 s, rather than after the 8 s plymouth waits for a DRM device, which dom0
  does not have under Xen

* Mon Dec 07 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 1.1.0-5.1
- For EL10: without the dependencies on fontconfig and gnu-free-sans-fonts, a workaround for EL7's plymouth-scripts,
  nor the BuildRequires on kernel-devel
- The initrds not built again by the scriptlets, whose macros EL10 does not have: the installer builds them right
  after, and the next kernel update on the hosts
- Unpack the sources in a directory without the version, for the compiler cache across versions

* Wed Jul 10 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-5
- Fix typo in previous change: it's gnu-free-sans-fonts

* Wed Jul 10 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-4
- Also add back dependency to gnu-free-sans-font, for predictable dep solving

* Wed Jul 10 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-3
- Add dependency to fontconfig back, to compensate for missing dependency
  in plymouth-scripts.

* Thu Jun 20 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-2
- Remove unnecessary dependency to gnu-free-sans-font

* Mon Nov 14 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-1
- New theme

* Fri Sep 16 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.0.0-7
- Rebuild for XCP-ng 8.3

* Wed Jul 01 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.0.0-6
- Rebuild for XCP-ng 8.2

* Fri Dec 20 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.0.0-5
- Rebuild for XCP-ng 8.1

* Thu May 02 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.0.0-4
- Rebuild for XCP-ng 8.0.0

* Mon Sep 24 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.0.0-3
- Fix upgrade issue: do not set theme back to text upon upgrade

* Thu Sep 13 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.0.0-2
- Rebuild for XCP-ng 7.6.0
