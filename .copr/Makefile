# COPR ejecuta: make -f .copr/Makefile srpm outdir=<carpeta> spec=<archivo .spec>
TOP     := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
VERSION := $(shell sed -n 's/^Version:[[:space:]]*//p' $(TOP)/gitmap.spec)
TMP     := $(shell mktemp -d)

srpm:
	dnf -y install git-core rpm-build
	git config --global --add safe.directory '*'
	git -C $(TOP) archive --prefix=gitmap-$(VERSION)/ -o $(TMP)/gitmap-$(VERSION).tar.gz HEAD
	rpmbuild -bs --define "_sourcedir $(TMP)" --define "_srcrpmdir $(outdir)" $(TOP)/gitmap.spec
