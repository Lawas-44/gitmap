Name:           gitmap
Version:        0.2.0
Release:        1%{?dist}
Summary:        Ver las ramas, commits y cambios de un repositorio git en la terminal

License:        MIT
URL:            https://github.com/Lawas-44/gitmap
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  git-core
Requires:       git-core >= 2.31

%description
gitmap muestra un repositorio de git de un vistazo sin salir de la terminal:
grafo de ramas, merges y tags con colores, los cambios de cada commit archivo
por archivo y búsqueda por mensaje, autor, código, archivo o fecha.
Es de solo lectura: nunca modifica el repositorio.

%prep
%autosetup -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l gitmap

%check
%pyproject_check_import
%pytest

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/gitmap
%{_mandir}/man1/gitmap.1*

%changelog
* Wed Dec 09 2026 Lawas-44 - 0.2.0-1
- Primer paquete RPM
