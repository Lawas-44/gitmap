# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
"""Modos que imprimen en la terminal sin abrir la interfaz."""
from collections import Counter

from rich.console import Console
from rich.table import Table
from rich.text import Text

from gitmap.app import (AMARILLO, GRIS, VERDE, color_autor, en_espanol,
                        pintar_cabecera, pintar_diff, pintar_lista, pintar_menu)
from gitmap.datos import (Commit, ErrorGit, argumentos_log, git, leer_detalle,
                          leer_diff, leer_remotas, limpiar, resolver)


def _linea(consola: Console, texto: Text) -> None:
    if consola.is_terminal:  # recorta al ancho; redirigido a un archivo sale entero
        consola.print(texto, no_wrap=True, overflow="ellipsis")
    else:
        consola.print(texto, soft_wrap=True)


def mapa(consola: Console, repo: str, commits: list[Commit]) -> None:
    for texto in pintar_lista(commits, leer_remotas(repo), con_hash=True):
        _linea(consola, texto)


def ver(consola: Console, repo: str, ref: str) -> None:
    hash = resolver(repo, ref)
    autor, fecha = git(repo, "show", "-s", "--no-show-signature",
                       "--format=%an%x1f%ar", hash).strip().split("\x1f")
    commit = Commit(hash, (), limpiar(autor), fecha, (), "")
    detalle = leer_detalle(repo, hash)
    consola.print(pintar_cabecera(commit, detalle))
    consola.print()
    for opcion in pintar_menu(detalle.archivos):
        _linea(consola, opcion)
    for archivo in detalle.archivos:
        consola.print()
        consola.rule(Text(archivo.ruta, "bold"), style=GRIS)
        consola.print(pintar_diff(leer_diff(repo, hash, archivo.original)), soft_wrap=True)


def ramas(consola: Console, repo: str) -> None:
    salida = git(repo, "for-each-ref", "--sort=-committerdate", "refs/heads",
                 "--format=%(HEAD)%1f%(refname)%1f%(authorname)%1f"
                 "%(committerdate:relative)%1f%(subject)")
    tabla = Table(border_style=GRIS)
    for columna in ("Rama", "Estado", "Último commit", "Autor", "Cuándo"):
        tabla.add_column(columna)
    for linea in salida.split("\n"):
        if not linea:
            continue
        actual, ref, autor, fecha, asunto = linea.split("\x1f", 4)
        try:
            pendientes = int(git(repo, "rev-list", "--count", "--end-of-options", f"HEAD..{ref}"))
        except ErrorGit:
            pendientes = None
        if actual == "*":
            estado = Text("★ actual", AMARILLO)
        elif pendientes == 0:
            estado = Text("✓ unida", VERDE)
        else:
            estado = Text(f"{pendientes or '?'} sin unir", "#f7768e")
        autor = limpiar(autor)
        tabla.add_row(Text(limpiar(ref.removeprefix("refs/heads/")), "bold"), estado,
                      Text(limpiar(asunto)), Text(autor, color_autor(autor)),
                      Text(en_espanol(fecha), GRIS))
    consola.print(tabla)


def resumen(consola: Console, repo: str, filtros: dict) -> bool:
    args = argumentos_log(repo, **filtros)
    autores = Counter(limpiar(a) for a in
                      git(repo, "log", "--format=%an", *args).split("\n") if a)
    if not autores:
        return False
    # --name-only -z separa con \0 y deja un \n delante de cada grupo
    archivos = Counter(
        limpiar(r.strip("\n")) for r in
        git(repo, "log", "--format=", "--name-only", "-z", "--no-renames", *args).split("\0")
        if r.strip("\n"))
    ramas_total = len(git(repo, "for-each-ref", "--format=x", "refs/heads").split())
    tags_total = len(git(repo, "for-each-ref", "--format=x", "refs/tags").split())

    consola.print(Text(f"{sum(autores.values())} commits · {len(autores)} autores · "
                       f"{ramas_total} ramas · {tags_total} tags", "bold"))
    for titulo, datos, color in (("Commits por autor", autores.most_common(10), color_autor),
                                 ("Archivos más modificados", archivos.most_common(10),
                                  lambda _: "#7aa2f7")):
        if not datos:
            continue
        consola.print("\n" + titulo, style=AMARILLO)
        ancho = max(Text(nombre).cell_len for nombre, _ in datos)
        for nombre, veces in datos:
            linea = Text(nombre + " " * (ancho - Text(nombre).cell_len + 2))
            linea.append("█" * max(1, round(30 * veces / datos[0][1])), color(nombre))
            linea.append(f" {veces}", GRIS)
            _linea(consola, linea)
    return True
