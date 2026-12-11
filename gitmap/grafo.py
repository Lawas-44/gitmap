# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
from dataclasses import dataclass

from rich.text import Text

from gitmap.datos import Commit

COLORES = ["#7aa2f7", "#bb9af7", "#9ece6a", "#e0af68", "#7dcfff", "#f7768e"]


@dataclass(frozen=True)
class Fila:
    commit: Commit
    columna: int
    activos: tuple[int, ...]
    cierra: tuple[int, ...]
    abre: tuple[int, ...]
    debajo: tuple[int, ...]


def _libre(carriles: list) -> int:
    if None not in carriles:
        carriles.append(None)
    return carriles.index(None)


def _vivos(carriles: list) -> tuple[int, ...]:
    return tuple(i for i, espera in enumerate(carriles) if espera)


def calcular(commits: list[Commit]) -> list[Fila]:
    carriles = []  # en cada posición, el hash que ese carril espera
    filas = []
    for commit in commits:
        esperan = [i for i, h in enumerate(carriles) if h == commit.hash]
        columna = esperan[0] if esperan else _libre(carriles)
        cierra = tuple(esperan[1:])
        for i in cierra:
            carriles[i] = None

        carriles[columna] = commit.hash
        activos = tuple(i for i in _vivos(carriles) if i != columna)

        carriles[columna] = commit.padres[0] if commit.padres else None
        abre = []
        for padre in commit.padres[1:]:
            if padre in carriles:
                i = carriles.index(padre)
            else:
                i = _libre(carriles)
                carriles[i] = padre
            abre.append(i)

        filas.append(Fila(commit, columna, activos, cierra, tuple(abre),
                          _vivos(carriles)))
    return filas


def _color(carril: int) -> str:
    return COLORES[carril % len(COLORES)]


def _union(columna: int, extremos: dict, pasan: set) -> Text:
    """Línea horizontal que une `columna` con los carriles de `extremos`."""
    izq = min(columna, *extremos)
    der = max(columna, *extremos)
    linea = Text()
    for i in range(max(der, *pasan, 0) + 1):
        dentro = izq < i < der
        if i == columna:
            simbolo = "┼" if dentro else "├" if der > columna else "┤"
        elif i in extremos:
            simbolo = extremos[i]
        elif i in pasan:
            simbolo = "┼" if dentro else "│"
        else:
            simbolo = "─" if dentro else " "
        linea.append(simbolo, _color(i))
        linea.append("─" if izq <= i < der else " ",
                     _color(der if i >= columna else izq))
    linea.rstrip()
    return linea


def _del_commit(fila: Fila) -> Text:
    linea = Text()
    for i in range(max(fila.columna, *fila.activos, 0) + 1):
        if i == fila.columna:
            linea.append("●", _color(i))
        else:
            linea.append("│" if i in fila.activos else " ", _color(i))
        linea.append(" ")
    linea.rstrip()
    return linea


def dibujar(fila: Fila) -> list[Text]:
    lineas = []
    if fila.cierra:
        extremos = {i: "╯" if i > fila.columna else "╰" for i in fila.cierra}
        lineas.append(_union(fila.columna, extremos, set(fila.activos)))
    lineas.append(_del_commit(fila))
    if fila.abre:
        extremos = {}
        for i in fila.abre:
            derecha = i > fila.columna
            if i in fila.activos:  # el carril ya existía
                extremos[i] = "┤" if derecha else "├"
            else:
                extremos[i] = "╮" if derecha else "╭"
        pasan = set(fila.activos) - set(fila.abre)
        lineas.append(_union(fila.columna, extremos, pasan))
    return lineas


def linea_del_commit(fila: Fila) -> int:
    return 1 if fila.cierra else 0
