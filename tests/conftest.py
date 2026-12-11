# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
import subprocess

import pytest


@pytest.fixture
def repo(tmp_path):
    def g(*args):
        subprocess.run(
            ["git", "-C", str(tmp_path), "-c", "user.name=Ana",
             "-c", "user.email=ana@example.com", *args],
            check=True, capture_output=True,
        )

    def commit(archivo, contenido, mensaje):
        (tmp_path / archivo).write_bytes(contenido)
        g("add", archivo)
        g("commit", "-m", mensaje)

    g("init", "-b", "main")
    commit("a.txt", b"uno\n", "Inicio")
    g("switch", "-c", "login")
    commit("b.txt", b"clave\n", "[red]Valida\x1b[31m clave")
    g("switch", "main")
    commit("a.txt", b"uno\ndos\n", "Corrige typo")
    g("merge", "--no-ff", "login", "-m", "Merge login")
    return str(tmp_path)
