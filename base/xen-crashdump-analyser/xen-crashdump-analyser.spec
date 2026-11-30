%global package_speccommit 0e269ea71d54a52baa31ce7b3af6dfb8417601d4
%{!?xsrel: %global xsrel 1}
%global package_srccommit v2.6.3

Name: xen-crashdump-analyser
Summary: Xen crashdump analyser
Version: 2.6.3
Release: %{?xsrel}.2%{?dist}
# the crash dumps of Xen on x86, with x86 assembly
ExclusiveArch: %{x86_64}
License: GPL
Group: Applications/System
Source0: xen-crashdump-analyser-2.6.3.tar.gz
Patch0: 0001-Sort-the-Makefiles-of-the-sources-for-reproducible-builds.patch
BuildRequires: gcc-c++
%{?_cov_buildrequires}

%description
                      * Xen Crashdump Analyser *
                   --------------------------------
                   a tool for analysing Xen crashes
                   --------------------------------

See http://xenbits.xen.org/people/andrewcoop/ for detailed usage
instructions, examples and more.

%prep
%autosetup -p1 -n %{name} -C
%{?_cov_prepare}

%build
%{?_cov_wrap} %{__make} VERSION=%{version}

%install
%{__rm} -rf %{buildroot}
%{__install} -D -m755 %{name} %{buildroot}%{_libdir}/xen/bin/%{name}
%{?_cov_install}

%files
%defattr(-,root,root,-)
%{_libdir}/xen/bin/%{name}

%{?_cov_results_package}

%changelog
* Mon Nov 30 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 2.6.3-1.2
- Sort the Makefiles of the sources, for the same binary whatever the filesystem

* Fri Nov 27 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 2.6.3-1.1
- Unpack the sources in a directory without the version, for the compiler cache across versions
- Remove the clean section, which rpm no longer runs
- Built for x86_64 only: it analyses the crash dumps of Xen on x86, with x86 assembly

* Thu Jan 22 2026 Chunjie Zhu <chunjie.zhu@citrix.com> - 2.6.3-1
- CA-422872: fix one byte overflow
- update source repo

* Tue Sep 23 2025 Chunjie Zhu <chunjie.zhu@citrix.com> - 2.6.2-1
- CA-415346: xen crashdump does not contain DMV data

* Tue Jan 21 2025 XenServer Rebuild <rebuild@xenserver.com> - 2.6.1-3
- CP-53310: XenServer 9 rebuild

* Mon Jan 15 2024 Roger Pau Monné <roger.pau@citrix.com> - 2.6.1-1
- Fix for fetching dom0 console with kernels >= 5.10
- Fix to deal with Xen builds without PV32 support.

* Wed Jun 01 2022 Roger Pau Monné <roger.pau@citrix.com> - 2.5.6-1
- Remove shr_pages field usage to cope with upstream removal

* Tue Nov 02 2021 Igor Druzhinin <igor.druzhinin@citrix.com> - 2.5.5-3
- CP-38201: Enable static analysis with Coverity

* Fri Feb 21 2020 Steven Woods <steven.woods@citrix.com> - 2.5.5-2
- CP33120: Add Coverity build macros

* Fri Dec 06 2019 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.5.5-1
- Dump each domain's shared_info page

* Thu Sep 26 2019 Igor Druzhinin <igor.druzhinin@citrix.com> - 2.5.4-1
- CA-324788: new way to check is_hvm domain

* Fri Sep 28 2018 Ross Lagerwall <ross.lagerwall@citrix.com> - 2.5.3-1
- CA-297601: xen-crashdump-analyser doesn't read v4.14 kernel log buffer correctly

* Tue Nov 07 2017 Simon Rowe <simon.rowe@citrix.com> - 2.5.2-1
- CA-263292: Make error a warning instead
- CA-263292: Copy vCPU state earlier

* Wed May 08 2013 Andrew Cooper <andrew.cooper3@citrix.com>
Version 2.4.1
- Find VCPU state on IST stacks when appropriate

* Fri Apr 12 2013 Andrew Cooper <andrew.cooper3@citrix.com>
Version 2.4.0
- Various bug fixes
- Add debugging info for console rings
- Allow detection of a Xen debug build
- Doxygen updates
- Move classes into namespaces

* Mon Oct 08 2012 Andrew Cooper <andrew.cooper3@citrix.com>
Version 2.3.0
- Improve error messages and logging support
- Try to leave a meaningful log when the filesystem is out of space
- Print PCPU numbers in decimal rather than hex
- Various bug fixes and cleanups

* Wed Aug 22 2012 Andrew Cooper <andrew.cooper3@citrix.com>
Version 2.2.0
- Add checks for domain paging support
- Collect CPU information for decoding vendor-specific data
- Add option to dump Xen domain and vcpu structures
- Various bug fixes and cleanups

* Tue Jun 12 2012 Andrew Cooper <andrew.cooper3@citrix.com>
Version 2.1.0
- Print domain handles from Xen (includes VM UUID)

* Thu Jun 07 2012 Andrew Cooper <andrew.cooper3@citrix.com>
Version 2.0.0
- Change to GPLv2
- Significant refactoring

* Tue Mar 27 2012 Andrew Cooper <andrew.cooper3@citrix.com>
Version 1.1.0
- Numerous minor fixes

* Thu Jan 19 2012 Andrew Cooper <andrew.cooper3@citrix.com>
Version 1.0.0
- Initial version.
