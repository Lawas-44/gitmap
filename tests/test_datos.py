import subprocess
from pathlib import Path

import pytest

from gitmap.datos import ErrorGit, leer_commits, leer_detalle, leer_diff, limpiar


def test_lee_commits_y_padres(repo):
    commits = leer_commits(repo)
    assert len(commits) == 4
    assert commits[0].asunto == "Merge login"
    assert len(commits[0].padres) == 2
    assert commits[-1].padres == ()
    assert "HEAD -> main" in commits[0].refs


def test_limpiar_quita_control():
    assert limpiar("a\x1b[31mb\tc\nd\x07") == "a[31mb    c\nd"


def test_corchetes_se_conservan_y_escape_no(repo):
    asuntos = [c.asunto for c in leer_commits(repo)]
    assert "[red]Valida[31m clave" in asuntos


def test_fuera_de_un_repo(tmp_path):
    with pytest.raises(ErrorGit):
        leer_commits(str(tmp_path))


def test_merge_muestra_cambios(repo):
    merge = leer_commits(repo)[0]
    detalle = leer_detalle(repo, merge.hash)
    assert [(a.ruta, a.mas, a.menos) for a in detalle.archivos] == [("b.txt", 1, 0)]
    assert "+clave" in leer_diff(repo, merge.hash, "b.txt")


def test_diff_enorme_se_corta(repo):
    diff = leer_diff(repo, leer_commits(repo)[0].hash, "b.txt", max_lineas=2)
    assert diff.splitlines()[-1] == "… diff cortado a 2 líneas"
    assert len(diff.splitlines()) == 3


def test_binario_y_no_utf8(repo):
    (Path(repo) / "x.bin").write_bytes(b"\x00\x01")
    (Path(repo) / "latin.txt").write_bytes(b"a\xf1o\n")
    for args in (["add", "."], ["-c", "user.name=Ana", "-c",
                 "user.email=ana@example.com", "commit", "-m", "datos"]):
        subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)
    detalle = leer_detalle(repo, leer_commits(repo)[0].hash)
    binario = next(a for a in detalle.archivos if a.ruta == "x.bin")
    assert (binario.mas, binario.menos) == (None, None)
    assert "a\ufffdo" in leer_diff(repo, leer_commits(repo)[0].hash, "latin.txt")


def test_diff_de_un_solo_archivo_desde_subcarpeta(repo):
    sub = Path(repo) / "sub"
    sub.mkdir()
    (sub / "a*.txt").write_text("estrella\n")
    (sub / "ab.txt").write_text("otro\n")
    for args in (["add", "."], ["-c", "user.name=Ana", "-c",
                 "user.email=ana@example.com", "commit", "-m", "sub"]):
        subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)
    diff = leer_diff(str(sub), leer_commits(repo)[0].hash, "sub/a*.txt")
    assert "+estrella" in diff and "+otro" not in diff
