%bcond_with     debug
%bcond_with     debuginfo

Name:           zfs-kmod
Version:        2.2.12
Release:        1.1%{?dist}

Summary:        Kernel module(s)
Group:          System Environment/Kernel
License:        CDDL
URL:            https://github.com/openzfs/zfs
# not %%kernel_module_package_buildreqs, whose kernel-devel is AlmaLinux's
BuildRequires:  kernel-xcpng-devel
BuildRequires:  dwarves
BuildRequires:  elfutils-libelf-devel
BuildRequires:  gcc
BuildRequires:  make
Source0:        zfs-%{version}.tar.gz
BuildRoot:      %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)

# LDFLAGS are not sanitized by arch/*/Makefile for these architectures.
%ifarch ppc ppc64 ppc64le aarch64
%global __global_ldflags %{nil}
%endif

%description
This package contains the ZFS kernel modules.

%define kmod_name zfs

# not %%kernel_module_package, which builds for the kernels of AlmaLinux
%package -n kmod-%{kmod_name}
Summary:        ZFS kernel module(s)
Group:          System Environment/Kernel
Provides:       %{name} = %{version}-%{release}
Requires:       zfs = %{version}
Conflicts:      zfs-dkms
# kernel-xcpng-devel defines the macro: it is only known in the build root
%{?kernel_version:Requires: kernel-uname-r = %{kernel_version}}
Requires(post): kmod
Requires(postun): kmod

%description -n kmod-%{kmod_name}
This package contains the ZFS kernel modules, for the kernel of XCP-ng.

%define ksrc %{_usrsrc}/kernels/%{kernel_version}-%{_arch}
%define kobj %{ksrc}

%package -n kmod-%{kmod_name}-devel
Summary:        ZFS kernel module(s) devel common
Group:          System Environment/Kernel

%description -n  kmod-%{kmod_name}-devel
This package provides the header files and objects to build kernel modules.

%prep
if ! [ -d "%{ksrc}"  ]; then
        echo "Kernel build directory isn't set properly, cannot continue"
        exit 1
fi

%if %{with debug}
%define debug --enable-debug
%else
%define debug --disable-debug
%endif

%if %{with debuginfo}
%define debuginfo --enable-debuginfo
%else
%define debuginfo --disable-debuginfo
%endif

%autosetup -p1 -n %{kmod_name} -C

%build
%configure \
        --with-config=kernel \
        --with-linux=%{ksrc} \
        --with-linux-obj=%{kobj} \
        %{debug} \
        %{debuginfo} \
        %{?kernel_cc} \
        %{?kernel_ld} \
        %{?kernel_llvm} \
        %{?kernel_cross_compile} \
        %{?kernel_arch}
%make_build

%install
make install \
        DESTDIR=${RPM_BUILD_ROOT} \
        INSTALL_MOD_DIR=extra/%{kmod_name}
%{__rm} -f %{buildroot}/lib/modules/%{kernel_version}/modules.*

# find-debuginfo.sh only considers executables
%{__chmod} u+x  %{buildroot}/lib/modules/%{kernel_version}/extra/*/*

%post -n kmod-%{kmod_name}
/usr/sbin/depmod %{kernel_version}

%postun -n kmod-%{kmod_name}
# its directory is gone when the kernel was removed with it
if [ -d /lib/modules/%{kernel_version}/kernel ]; then
    /usr/sbin/depmod %{kernel_version}
fi

%files -n kmod-%{kmod_name}
%license COPYRIGHT LICENSE NOTICE
/lib/modules/%{kernel_version}/extra/%{kmod_name}

%files -n kmod-%{kmod_name}-devel
%{_usrsrc}/%{kmod_name}-%{version}

%changelog
* Tue Dec 22 2026 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 2.2.12-1.1
- Build against kernel-xcpng-devel, for the kernel of XCP-ng only, and require it
- Don't sign the modules
- Unpack the sources in a directory without the version, for the compiler cache
