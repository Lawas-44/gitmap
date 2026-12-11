# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
import pytest

from gitmap.__main__ import main
from gitmap.datos import leer_commits


def salida(capsys, *args):
    main(list(args))
    return capsys.readouterr().out


def test_mapa(repo, capsys):
    texto = salida(capsys, repo, "-m")
    assert "Merge login" in texto and "├─╮" in texto
    assert "\x1b" not in texto


def test_filtros_dan_lista_plana(repo, capsys):
    texto = salida(capsys, repo, "-m", "-b", "TYPO")
    assert "Corrige typo" in texto and "Inicio" not in texto and "├" not in texto
    assert [c.asunto for c in leer_commits(repo, codigo="dos")] == ["Corrige typo"]
    assert len(leer_commits(repo, autor="ana", archivo="b.txt")) == 1


def test_rama(repo, capsys):
    texto = salida(capsys, repo, "-m", "-r", "login")
    assert "Inicio" in texto and "Merge login" not in texto


def test_ver_ramas_resumen(repo, capsys):
    assert "+dos" in salida(capsys, repo, "--ver", "HEAD~1")
    assert "unida" in salida(capsys, repo, "--ramas")
    texto = salida(capsys, repo, "--resumen")
    assert "4 commits · 1 autores · 2 ramas" in texto and "a.txt" in texto


@pytest.mark.parametrize("args, codigo", [
    (["-b", "no-existe"], "ningún commit"),
    (["--ver", "--output=robado"], None),
    (["-r", "nada"], "no existe"),
    (["-n", "0"], None),
    (["-m", "--ramas"], None),
])
def test_errores(repo, args, codigo, tmp_path):
    with pytest.raises(SystemExit) as error:
        main([repo, *args])
    assert error.value.code not in (0, None)
    if codigo:
        assert codigo in str(error.value.code)
    assert not (tmp_path / "robado").exists()


def test_rama_con_forma_de_opcion_no_se_ejecuta(repo, tmp_path):
    with pytest.raises(SystemExit):
        main([repo, "-m", "--rama=--output=robado"])
    assert not (tmp_path / "robado").exists()
