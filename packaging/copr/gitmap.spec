# Spec de COPR (lawas44/gitmap). El spec para Fedora oficial es gitmap.spec.
# En Fedora se usan los paquetes del sistema (python3-textual).
# En Rocky / RHEL / AlmaLinux textual no existe, así que se incluye
# dentro del paquete, en /usr/share/gitmap/lib, junto con sus dependencias.
%if 0%{?rhel}
%global bundled 1
%if 0%{?rhel} == 9
%global pyname python3.12
%global pybin  /usr/bin/python3.12
%else
%global pyname python3
%global pybin  /usr/bin/python3
%endif
%global libdir_gitmap %{_datadir}/%{name}/lib
# El código incluido no se compila a .pyc ni genera dependencias automáticas
%global __brp_python_bytecompile %{nil}
%global _python_bytecompile_extra 0
%global __requires_exclude_from ^%{libdir_gitmap}/.*$
%global __provides_exclude_from ^%{libdir_gitmap}/.*$
%endif

Name:           gitmap
Version:        0.3.1
Release:        1%{?dist}
Summary:        Ver las ramas, commits y cambios de un repositorio git en la terminal

License:        MIT
URL:            https://github.com/Lawas-44/gitmap
Source0:        %{name}-%{version}.tar.gz
# Ruedas (wheels) de textual y sus dependencias, ver vendor-requirements.txt
Source1:        %{name}-vendor-%{version}.tar.gz

BuildArch:      noarch
Requires:       git-core >= 2.31

%if 0%{?bundled}
BuildRequires:  %{pyname}
BuildRequires:  %{pyname}-pip
Requires:       %{pyname}
Provides:       bundled(python3dist(textual)) = 8.2.8
Provides:       bundled(python3dist(rich)) = 15.0.0
%else
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  git-core
%endif

%description
gitmap muestra un repositorio de git de un vistazo sin salir de la terminal:
grafo de ramas, merges y tags con colores, los cambios de cada commit archivo
por archivo y búsqueda por mensaje, autor, código, archivo o fecha.
Es de solo lectura: nunca modifica el repositorio.

%prep
%autosetup -n %{name}-%{version} -a 1

%if ! 0%{?bundled}
%generate_buildrequires
%pyproject_buildrequires
%endif

%build
%if ! 0%{?bundled}
%pyproject_wheel
%endif

%install
%if 0%{?bundled}
%{pybin} -m pip install --no-index --find-links vendor --no-compile \
    --disable-pip-version-check --target %{buildroot}%{libdir_gitmap} \
    -r vendor-requirements.txt
rm -rf %{buildroot}%{libdir_gitmap}/bin
find %{buildroot}%{libdir_gitmap} -name direct_url.json -delete
cp -a gitmap %{buildroot}%{libdir_gitmap}/
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/gitmap <<'LAUNCHER'
#!/bin/sh
PYTHONPATH=%{libdir_gitmap} exec %{pybin} -s -m gitmap "$@"
LAUNCHER
chmod 0755 %{buildroot}%{_bindir}/gitmap
install -Dpm 0644 man/gitmap.1 %{buildroot}%{_mandir}/man1/gitmap.1
%else
%pyproject_install
%pyproject_save_files -l gitmap
%endif

%check
%if 0%{?bundled}
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=%{buildroot}%{libdir_gitmap} %{pybin} -s -c "import gitmap.app, gitmap.__main__"
%else
%pyproject_check_import
%pytest
%endif

%if 0%{?bundled}
%files
%license LICENSE
%{libdir_gitmap}/
%dir %{_datadir}/%{name}
%else
%files -f %{pyproject_files}
%endif
%doc README.md
%{_bindir}/gitmap
%{_mandir}/man1/gitmap.1*

%changelog
* Fri Dec 11 2026 Lawas-44 - 0.3.1-1
- Cabeceras SPDX de licencia en el código (sugerencia de la revisión de Fedora)

* Wed Dec 09 2026 Lawas-44 - 0.3.0-1
- Endurecimiento de seguridad; spec de Fedora separado en gitmap.spec

* Wed Dec 09 2026 Lawas-44 - 0.2.0-2
- Soporte para Rocky Linux / RHEL / AlmaLinux 9 y 10 (textual incluido)

* Wed Dec 09 2026 Lawas-44 - 0.2.0-1
- Primer paquete RPM
