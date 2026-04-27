# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Лицензия: ООО "НАЙС СОФТ ГРУПП" — все права защищены

# Начало файла с макросами для сборки проектов с использованием CMake
# Эти макросы упрощают настройку, сборку и установку проектов через CMake в RPM.

# Суффикс для 64-битных библиотек
%_cmake_lib_suffix64 -DLIB_SUFFIX=""

# Включение сборки разделяемых библиотек
%_cmake_shared_libs -DBUILD_SHARED_LIBS:BOOL=ON

# Отключение RPATH в сборке
%_cmake_skip_rpath -DCMAKE_SKIP_RPATH:BOOL=ON

# Версия CMake (заполняется при сборке)
%_cmake_version @@CMAKE_VERSION@@

# Путь к утилите cmake
%__cmake /usr/bin/cmake

# Путь к утилите ctest
%__ctest /usr/bin/ctest

# Директория сборки (по умолчанию вне исходников, если не указано иное)
%__cmake_builddir %{!?__cmake_in_source_build:%{_vpath_builddir}}%{?__cmake_in_source_build:.}

# Основной макрос для настройки CMake
# Устанавливает флаги компиляции, отключает лишние оптимизации, задает пути установки
%cmake \
%if 0%{?set_build_flags} \
  %set_build_flags \
%else \
  CFLAGS="${CFLAGS:-%optflags}" ; export CFLAGS ; \
  CXXFLAGS="${CXXFLAGS:-%optflags}" ; export CXXFLAGS ; \
  FFLAGS="${FFLAGS:-%optflags%{?_fmoddir: -I%_fmoddir}}" ; export FFLAGS ; \
  FCFLAGS="${FCFLAGS:-%optflags%{?_fmoddir: -I%_fmoddir}}" ; export FCFLAGS ; \
  %{?__global_ldflags:LDFLAGS="${LDFLAGS:-%__global_ldflags}" ; export LDFLAGS ;} \
%endif \
  %__cmake \\\
        %{!?__cmake_in_source_build:-S "%{_vpath_srcdir}"} \\\
        %{!?__cmake_in_source_build:-B "%{__cmake_builddir}"} \\\
        -DCMAKE_C_FLAGS_RELEASE:STRING="-DNDEBUG" \\\
        -DCMAKE_CXX_FLAGS_RELEASE:STRING="-DNDEBUG" \\\
        -DCMAKE_Fortran_FLAGS_RELEASE:STRING="-DNDEBUG" \\\
        -DCMAKE_VERBOSE_MAKEFILE:BOOL=ON \\\
        -DCMAKE_INSTALL_DO_STRIP:BOOL=OFF \\\
        -DCMAKE_INSTALL_PREFIX:PATH=%{_prefix} \\\
        -DINCLUDE_INSTALL_DIR:PATH=%{_includedir} \\\
        -DLIB_INSTALL_DIR:PATH=%{_libdir} \\\
        -DSYSCONF_INSTALL_DIR:PATH=%{_sysconfdir} \\\
        -DSHARE_INSTALL_PREFIX:PATH=%{_datadir} \\\
%if "%{?_lib}" == "lib64" \
        %{?_cmake_lib_suffix64} \\\
%endif \
        %{?_cmake_shared_libs}

%cmake_build \
  %__cmake --build "%{__cmake_builddir}" %{?_smp_mflags} --verbose

%cmake_install \
  DESTDIR="%{buildroot}" %__cmake --install "%{__cmake_builddir}"

%cmake64_install \
pushd build64 \
DESTDIR="%{buildroot}" %__cmake --install "%{__cmake_builddir}" \
popd

%cmake32_install \
pushd build32 \
make DESTDIR=$PWD/DESTDIR install \
mkdir -pv %{buildroot}/usr/lib32 \
cp -vr DESTDIR/usr/lib32/* %{buildroot}/usr/lib32 \
sleep 1 \
rm -rf DESTDIR \
for lib in $(find %{buildroot}/usr/lib32 -type f -name "*.so.*"); do \
    chmod -v 755 "$lib"; \
    if file "$lib" | grep -q "ELF 64-bit"; then \
        echo "ERROR: !!!Found a 64-bit library in /usr/lib32: $lib" >&2 \
        file "$lib" >&2 \
        exit 1; \
    fi; \
done \
popd

%ctest(:-:) \
  cd "%{__cmake_builddir}" \
  %__ctest --output-on-failure --force-new-ctest-process %{?_smp_mflags} %{**} \
  cd -

%cmake@@CMAKE_MAJOR_VERSION@@ %cmake
%cmake@@CMAKE_MAJOR_VERSION@@_build %cmake_build
%cmake@@CMAKE_MAJOR_VERSION@@_install %cmake_install
%ctest@@CMAKE_MAJOR_VERSION@@(:-:) %ctest %{**}
