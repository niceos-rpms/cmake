%global major_version 4
%global minor_version 1
%global orig_name cmake

%bcond_with gui

Name:           cmake
Version:        4.1.4
Release:        1%{?dist}
Summary:        Cross-platform build system, testing and packaging tool
Summary(ru):    Кроссплатформенная система сборки, тестирования и упаковки ПО
License:        BSD-3-Clause AND LGPL-2.1-or-later
URL:            http://www.cmake.org
Source0:        https://cmake.org/files/v%{major_version}.%{minor_version}/%{orig_name}-%{version}.tar.gz
Source1:        macros.cmake
Source3:        %{name}.attr
Source4:        %{name}.prov
Source5:        %{name}.req
Source6:        macros.vpath

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

%if %{with bootstrap}
BuildRequires:  (coreutils or coreutils-selinux)
BuildRequires:  bzip2-devel
BuildRequires:  curl-devel
BuildRequires:  expat-devel
BuildRequires:  libarchive-devel
BuildRequires:  libgcrypt-devel
BuildRequires:  ncurses-devel
BuildRequires:  xz-devel
BuildRequires:  zlib-devel
%endif

%if %{with gui}
BuildRequires:  desktop-file-utils
BuildRequires:  qt4-devel
%define qt_gui --qt-gui
%endif

Requires:       bzip2
Requires:       expat
Requires:       libarchive
Requires:       libgcrypt
Requires:       ncurses
Requires:       zlib
Requires:       %{name}-filesystem = %{version}-%{release}

%description
CMake is a cross-platform build system generator. It is used to control the software
compilation process using simple configuration files, generating native build scripts for
a variety of compilers and operating systems. CMake also provides testing and packaging
features for software projects.

%description -l ru
CMake — кроссплатформенный генератор систем сборки. Он управляет процессом
компиляции с помощью простых конфигурационных файлов и генерирует нативные скрипты
сборки для различных компиляторов и операционных систем. Также CMake предоставляет
возможности тестирования и упаковки проектов.

%package filesystem
Summary:        Directories used by CMake modules
Summary(ru):    Каталоги, используемые модулями CMake

%description -n %{name}-filesystem
This package owns all directories used by CMake modules.

%description -l ru -n %{name}-filesystem
Пакет содержит (владение) всеми каталогами, используемыми модулями CMake.

%package gui
Summary:        Qt GUI for %{name}
Summary(ru):    Графический интерфейс Qt для %{name}
Requires:       %{name} = %{version}-%{release}

%description -n %{name}-gui
The %{name}-gui package contains the Qt based GUI for CMake.

%description -l ru -n %{name}-gui
Пакет %{name}-gui содержит графический интерфейс на базе Qt для CMake.

%prep
%autosetup

%build
sed -i '/"lib64"/s/64//' Modules/GNUInstallDirs.cmake &&

./bootstrap --prefix=/usr \
            --system-libs \
            --mandir=/share/man \
            --no-system-jsoncpp \
            --no-system-cppdap \
            --no-system-librhash \
            --datadir=/share/%{name} \
            --docdir=/share/doc/cmake-%{version} \
            --parallel=$(nproc) %{?qt_gui}

%make_build

%install
%make_install

install -Dpm 0644 %{SOURCE1} %{buildroot}%{_rpmmacrodir}/macros.%{name}

sed -i -e "s|@@CMAKE_VERSION@@|%{version}|" \
       -e "s|@@CMAKE_MAJOR_VERSION@@|%{major_version}|" \
       %{buildroot}%{_rpmmacrodir}/macros.%{name}

touch -r %{SOURCE1} %{buildroot}%{_rpmmacrodir}/macros.%{name}

install -p -m 0644 -D %{SOURCE3} %{buildroot}%{_rpmconfigdir}/fileattrs/%{name}.attr
install -p -m 0755 -D %{SOURCE4} %{buildroot}%{_rpmconfigdir}/%{name}.prov
install -p -m 0755 -D %{SOURCE5} %{buildroot}%{_rpmconfigdir}/%{name}.req
install -p -m 0755 -D %{SOURCE6} %{buildroot}%{_rpmconfigdir}/macros.d/macros.vpath

mkdir -p %{buildroot}%{_libdir}/cmake

find %{buildroot}%{_datadir}/%{name} -type d | \
  sed -e 's!^%{buildroot}!%%dir "!g' -e 's!$!"!g' > data_dirs.mf
find %{buildroot}%{_datadir}/%{name} -type f | \
  sed -e 's!^%{buildroot}!"!g' -e 's!$!"!g' > data_files.mf
find %{buildroot}%{_libdir}/%{orig_name} -type d | \
  sed -e 's!^%{buildroot}!%%dir "!g' -e 's!$!"!g' > lib_dirs.mf
find %{buildroot}%{_libdir}/%{orig_name} -type f | \
  sed -e 's!^%{buildroot}!"!g' -e 's!$!"!g' > lib_files.mf
find %{buildroot}%{_bindir} -type f -or -type l -or -xtype l | \
  sed -e '/.*-gui$/d' -e '/^$/d' -e 's!^%{buildroot}!"!g' -e 's!$!"!g' >> lib_files.mf

%if %{with gui}
desktop-file-install --delete-original \
  --dir=%{buildroot}%{_datadir}/applications \
  %{buildroot}%{_datadir}/applications/CMake.desktop
%endif

%check
make %{?_smp_mflags} test

%if %{with gui}
%post -n %{name}-gui
update-desktop-database &> /dev/null || :
update-mime-database %{_datadir}/mime &> /dev/null || :

%postun -n %{name}-gui
update-desktop-database &> /dev/null || :
update-mime-database %{_datadir}/mime &> /dev/null || :
%endif

%files -f data_files.mf -f lib_files.mf
%defattr(-,root,root)
%if %{with gui}
%exclude %{_docdir}/%{name}-%{version}/cmake-gui.*
%endif
%{_datadir}/bash-completion/completions/*
%{_datadir}/emacs/site-lisp/cmake-mode.el
%{_datadir}/vim/vimfiles/*
%{_datadir}/doc/cmake-%{version}/*
%{_datadir}/aclocal/*
%{_rpmmacrodir}/macros.%{name}
%{_rpmmacrodir}/macros.vpath
%{_rpmconfigdir}/fileattrs/%{name}.attr
%{_rpmconfigdir}/%{name}.prov
%{_rpmconfigdir}/%{name}.req

%files -n %{name}-filesystem -f data_dirs.mf -f lib_dirs.mf

%if %{with gui}
%files -n %{name}-gui
%{_docdir}/%{name}-%{version}/cmake-gui.*
%{_bindir}/cmake-gui
%{_datadir}/applications/CMake.desktop
%{_datadir}/mime/packages/cmakecache.xml
%{_datadir}/pixmaps/CMakeSetup32.png
%{_mandir}/man1/cmake-gui.1.gz
%endif

%changelog
* Wed Jan 07 2026 NiceOS Team <niceos@ncsgp.ru> - 4.1.4-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
