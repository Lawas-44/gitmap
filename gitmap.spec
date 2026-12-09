Name:           gitmap
Version:        0.3.0
Release:        %autorelease
Summary:        Terminal viewer for the branches, commits and changes of a git repository

License:        MIT
URL:            https://github.com/Lawas-44/gitmap
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel
# tests
BuildRequires:  python3-pytest
BuildRequires:  git-core

Requires:       git-core >= 2.31

%description
gitmap shows a git repository at a glance without leaving the terminal: a
colored graph of branches, merges and tags, the changes of every commit file
by file, and search by message, author, code, path or date. It also has
non-interactive modes that print the branch map, the branches that are not
merged yet and repository statistics.

gitmap is read-only: it never modifies the repository, and it does not run
external diff drivers, text converters or other programs configured by the
repository. The user interface is in Spanish.

%prep
%autosetup -p1

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l gitmap

%check
%pyproject_check_import
%pytest -v

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/gitmap
%{_mandir}/man1/gitmap.1*

%changelog
%autochangelog
