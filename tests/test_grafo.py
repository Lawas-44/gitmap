# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
from gitmap.datos import Commit
from gitmap.grafo import calcular, dibujar, linea_del_commit


def c(h, *padres):
    return Commit(h, padres, "Ana", "hoy", (), h)


def texto(commits):
    return [linea.plain for fila in calcular(commits) for linea in dibujar(fila)]


def test_rama_y_merge():
    commits = [c("M", "C", "L"), c("L", "B"), c("C", "B"), c("B")]
    assert texto(commits) == ["●", "├─╮", "│ ●", "● │", "├─╯", "●"]
    assert [linea_del_commit(f) for f in calcular(commits)] == [0, 0, 0, 1]


def test_pulpo_tres_padres():
    commits = [c("M", "A", "B", "C"), c("A"), c("B"), c("C")]
    assert texto(commits)[:2] == ["●", "├─╮─╮"]


def test_reutiliza_carril_libre():
    commits = [c("X"), c("Y")]
    assert [f.columna for f in calcular(commits)] == [0, 0]
