# COPR ejecuta: make -f .copr/Makefile srpm outdir=<carpeta> spec=<archivo .spec>
# Usa siempre packaging/copr/gitmap.spec (el de la raíz es el de Fedora oficial).
TOP     := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
SPEC    := $(TOP)/packaging/copr/gitmap.spec
VERSION := $(shell sed -n 's/^Version:[[:space:]]*//p' $(SPEC))
TMP     := $(shell mktemp -d)

srpm:
	dnf -y install git-core rpm-build python3-pip
	git config --global --add safe.directory '*'
	git -C $(TOP) archive --prefix=gitmap-$(VERSION)/ -o $(TMP)/gitmap-$(VERSION).tar.gz HEAD
	# Ruedas de textual y dependencias (solo se usan en Rocky/RHEL/AlmaLinux)
	python3 -m pip download --disable-pip-version-check --no-deps --only-binary=:all: \
		--python-version 3.12 --implementation py --abi none --platform any \
		-r $(TOP)/vendor-requirements.txt -d $(TMP)/vendor
	tar -czf $(TMP)/gitmap-vendor-$(VERSION).tar.gz -C $(TMP) vendor
	rpmbuild -bs --define "_sourcedir $(TMP)" --define "_srcrpmdir $(outdir)" $(SPEC)
