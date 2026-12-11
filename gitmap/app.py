# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
import re
from pathlib import Path

from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.content import Content
from textual.widgets import Footer, Header, Input, OptionList, Static

from gitmap.datos import (Archivo, Commit, Detalle, ErrorGit, git, leer_detalle,
                          leer_diff, leer_remotas, limpiar)
from gitmap.grafo import COLORES, calcular, dibujar, linea_del_commit

VERDE, ROJO, AMARILLO, GRIS = "#9ece6a", "#f7768e", "#e0af68", "#565f89"
HUNK = re.compile(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@ ?(.*)")


def color_autor(autor: str) -> str:
    # mismo autor, mismo color en toda la pantalla
    return COLORES[sum(map(ord, autor)) % len(COLORES)]


UNIDADES = {"second": "segundo", "minute": "minuto", "hour": "hora", "day": "día",
            "week": "semana", "month": "mes", "year": "año"}


def en_espanol(fecha: str) -> str:
    """"2 days ago" -> "hace 2 días". Si git ya responde en otro idioma, se deja igual."""
    if not fecha.endswith(" ago"):
        return fecha

    def unidad(m):
        palabra = UNIDADES[m[2]]
        if m[1] != "1":
            palabra += "es" if palabra == "mes" else "s"
        return f"{m[1]} {palabra}"

    texto = re.sub(rf"(\d+) ({'|'.join(UNIDADES)})s?", unidad, fecha[:-4])
    return "hace " + texto.replace(",", " y")


def barra(mas: int, menos: int, maximo: int, ancho: int = 10) -> Text:
    total = mas + menos
    llena = max(1, round(ancho * total / maximo)) if total else 0
    verde = round(llena * mas / total) if total else 0
    texto = Text()
    texto.append("█" * verde, VERDE)
    texto.append("█" * (llena - verde), ROJO)
    texto.append("░" * (ancho - llena), GRIS)
    return texto


def etiqueta(ref: str, color: str, remotas: set[str]) -> Text:
    if ref.startswith("tag: "):
        return Text(f" ⚑ {ref[5:]} ", f"bold #1a1b26 on {AMARILLO}")
    if ref.startswith("HEAD -> "):
        return Text(f" ★ {ref[8:]} ", f"bold #1a1b26 on {color}")
    if ref in remotas:
        return Text(f" ☁ {ref} ", "#c0caf5 on #3b4261")
    return Text(f" {ref} ", f"#1a1b26 on {color}")


def pintar_lista(commits: list[Commit], remotas: set[str] = frozenset(),
                 con_hash: bool = False) -> list[Text]:
    """Un Text por commit: el trozo de grafo y, junto al ●, sus datos."""
    filas = calcular(commits)
    dibujos = [dibujar(fila) for fila in filas]
    ancho = max(linea.cell_len for dibujo in dibujos for linea in dibujo)

    opciones = []
    for fila, dibujo in zip(filas, dibujos, strict=True):
        commit = fila.commit
        es_merge = len(commit.padres) > 1
        linea = dibujo[linea_del_commit(fila)]
        if es_merge:
            linea.plain = linea.plain.replace("●", "◆")
        linea.append(" " * (ancho - linea.cell_len + 2))
        if con_hash:
            linea.append(commit.hash[:7] + " ", AMARILLO)
        for ref in commit.refs:
            if ref.endswith("/HEAD"):
                continue
            linea.append_text(etiqueta(ref, COLORES[fila.columna % len(COLORES)], remotas))
            linea.append(" ")
        linea.append(commit.asunto, GRIS if es_merge else "")
        linea.append(f"  {commit.autor}", color_autor(commit.autor))
        linea.append(f" · {en_espanol(commit.fecha)}", GRIS)
        opciones.append(Text("\n").join(dibujo))
    return opciones


def pintar_cabecera(commit: Commit, detalle: Detalle) -> Text:
    asunto, _, cuerpo = detalle.mensaje.partition("\n")
    texto = Text()
    texto.append(asunto + "\n", "bold")
    texto.append(f"● {commit.autor}", color_autor(commit.autor))
    texto.append(f"  {en_espanol(commit.fecha)}  ", GRIS)
    texto.append(commit.hash[:7], AMARILLO)
    if cuerpo.strip():
        texto.append("\n\n" + cuerpo.strip())
    return texto


def pintar_menu(archivos: tuple[Archivo, ...]) -> list[Text]:
    maximo = max((a.mas + a.menos for a in archivos if a.mas is not None), default=0)
    opciones = []
    for archivo in archivos:
        carpeta, barra_final, nombre = archivo.ruta.rpartition("/")
        texto = Text()
        if archivo.mas is None:
            texto.append("  binario         ", GRIS)
        else:
            texto.append_text(barra(archivo.mas, archivo.menos, maximo, ancho=8))
            texto.append(f" {'+' + str(archivo.mas):>4}", VERDE)
            texto.append(f" {'-' + str(archivo.menos):>4}", ROJO)
        texto.append("  " + carpeta + barra_final, GRIS)
        texto.append(nombre, "bold")
        opciones.append(texto)
    return opciones


def pintar_diff(diff: str) -> Text:
    """Diff con números de línea (antes, después) y fondo en lo que cambió."""
    lineas = diff.split("\n")
    ancho = max(map(len, lineas))
    texto = Text(no_wrap=True)
    antes = despues = 0
    en_bloque = False  # fuera de un bloque @@, "---" y "+++" son cabeceras
    for linea in lineas:
        bloque = HUNK.match(linea)
        if bloque:
            en_bloque = True
            antes, despues = int(bloque[1]), int(bloque[2])
            texto.append(f"\n ⋯ línea {despues}  {bloque[3]}\n", f"italic {COLORES[4]}")
        elif linea.startswith("diff --git"):
            en_bloque = False
        elif not en_bloque:
            for prefijo, aviso in (("new file", "✚ archivo nuevo"),
                                   ("deleted file", "✖ archivo borrado"),
                                   ("Binary files", "◼ archivo binario")):
                if linea.startswith(prefijo):
                    texto.append(f" {aviso}\n", f"bold {AMARILLO}")
        elif linea.startswith("+"):
            texto.append(f"     {despues:>4} │", GRIS)
            texto.append(linea.ljust(ancho) + "\n", f"{VERDE} on #20303b")
            despues += 1
        elif linea.startswith("-"):
            texto.append(f"{antes:>4}      │", GRIS)
            texto.append(linea.ljust(ancho) + "\n", f"{ROJO} on #37222c")
            antes += 1
        elif linea.startswith(" "):
            texto.append(f"{antes:>4} {despues:>4} │", GRIS)
            texto.append(linea + "\n")
            antes += 1
            despues += 1
        else:
            texto.append(f" {linea}\n", GRIS)
    return texto


class GitMap(App):
    TITLE = "gitmap"
    CSS = """
    #commits, #panel > * {
        border: round $panel-lighten-2;
        border-title-color: $text-muted;
        border-subtitle-color: $text-muted;
        background: $background;
        padding: 0 1;
    }
    OptionList > .option-list--option-highlighted,
    OptionList:focus > .option-list--option-highlighted {
        background: #2f3552;
        color: $foreground;
        text-style: none;
    }
    #commits:focus, #panel > *:focus {
        border: round $accent;
        border-title-color: $accent;
        border-title-style: bold;
        background-tint: transparent;
    }
    #commits { width: 58%; height: 1fr; text-wrap: nowrap; text-overflow: ellipsis; }
    #panel { width: 42%; }
    #cabecera { height: auto; max-height: 9; }
    #archivos { height: auto; max-height: 35%; text-wrap: nowrap; text-overflow: ellipsis; }
    #cambios { height: 1fr; overflow-x: auto; }
    #diff { width: auto; min-width: 100%; }
    #buscador { display: none; border: round $accent; }
    """
    BINDINGS = [
        ("q", "quit", "Salir"),
        Binding("tab", "focus_next", "Siguiente panel", priority=True),
        ("slash", "buscar", "Buscar"),
        ("n", "siguiente", "Siguiente resultado"),
        Binding("escape", "cerrar_busqueda", "Cerrar búsqueda", show=False),
    ]

    def __init__(self, repo: str, commits: list[Commit], filtro: str = ""):
        super().__init__()
        self.filtro = filtro
        self.buscado = ""
        self.repo = repo
        self.commits = commits
        self.commit = commits[0]
        self.archivos: tuple[Archivo, ...] = ()

    def _git(self, *args: str) -> str:
        try:
            return limpiar(git(self.repo, *args)).strip()
        except ErrorGit:
            return ""

    def compose(self) -> ComposeResult:
        remotas = leer_remotas(self.repo)
        yield Header(icon="◆")
        with Horizontal():
            yield OptionList(*pintar_lista(self.commits, remotas), id="commits")
            with Vertical(id="panel"):
                with VerticalScroll(id="cabecera"):
                    yield Static(id="mensaje")
                yield OptionList(id="archivos")
                with VerticalScroll(id="cambios"):
                    yield Static(id="diff")
        yield Input(placeholder="mensaje, autor, rama o hash · Enter busca · Esc cierra",
                    id="buscador")
        yield Footer()

    def on_mount(self) -> None:
        self.theme = "tokyo-night"
        nombre = Path(self._git("rev-parse", "--show-toplevel") or self.repo).name
        rama = self._git("branch", "--show-current") or "HEAD suelto"
        self.sub_title = limpiar(f"{nombre} · rama {rama}")
        for selector, titulo in (("#commits", "Historial"), ("#cabecera", "Commit"),
                                 ("#archivos", "Archivos"), ("#cambios", "Cambios")):
            self.query_one(selector).border_title = titulo
        lista = self.query_one("#commits", OptionList)
        total = f"{len(self.commits)} commits"
        lista.border_subtitle = Content(f"{total} · {self.filtro}" if self.filtro else total)
        lista.focus()
        lista.highlighted = 0

    def action_buscar(self) -> None:
        buscador = self.query_one("#buscador", Input)
        buscador.display = True
        buscador.focus()

    def action_cerrar_busqueda(self) -> None:
        self.query_one("#buscador", Input).display = False
        self.query_one("#commits", OptionList).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.buscado = event.value.strip().lower()
        self.action_cerrar_busqueda()
        self.saltar(desde=0)

    def action_siguiente(self) -> None:
        actual = self.query_one("#commits", OptionList).highlighted or 0
        self.saltar(desde=actual + 1)

    def saltar(self, desde: int) -> None:
        if not self.buscado:
            return
        total = len(self.commits)
        for paso in range(total):  # da la vuelta al llegar al final
            i = (desde + paso) % total
            c = self.commits[i]
            if self.buscado in " ".join((c.hash, c.autor, c.asunto, *c.refs)).lower():
                self.query_one("#commits", OptionList).highlighted = i
                return
        self.notify("Sin resultados", severity="warning")

    # shortcut: git se llama en el hilo de la interfaz; usar un worker si va lento
    def on_option_list_option_highlighted(self, event) -> None:
        if event.option_list.id == "commits":
            self.mostrar_commit(self.commits[event.option_index])
        else:
            self.mostrar_archivo()

    def mostrar_commit(self, commit: Commit) -> None:
        menu = self.query_one("#archivos", OptionList)
        menu.clear_options()
        menu.border_subtitle = ""
        self.query_one("#diff", Static).update("")
        self.query_one("#cambios").border_title = "Cambios"
        self.commit, self.archivos = commit, ()
        try:
            detalle = leer_detalle(self.repo, commit.hash)
        except ErrorGit as error:
            self.query_one("#mensaje", Static).update(
                Text(f"No se pudo leer el commit: {limpiar(str(error))}", ROJO))
            return
        self.archivos = detalle.archivos
        self.query_one("#mensaje", Static).update(pintar_cabecera(commit, detalle))
        menu.border_subtitle = f"{len(detalle.archivos)} en este commit"
        menu.add_options(pintar_menu(detalle.archivos))
        if detalle.archivos:
            menu.highlighted = 0

    def mostrar_archivo(self) -> None:
        # se lee la selección actual: un aviso atrasado puede ser de otro commit
        indice = self.query_one("#archivos", OptionList).highlighted
        if indice is None:
            return
        archivo = self.archivos[indice]
        try:
            texto = pintar_diff(leer_diff(self.repo, self.commit.hash, archivo.original))
        except ErrorGit as error:
            texto = Text(f"No se pudo leer el archivo: {limpiar(str(error))}", ROJO)
        cambios = self.query_one("#cambios", VerticalScroll)
        # Content: un nombre con [corchetes] no se interpreta como formato
        cambios.border_title = Content(archivo.ruta)
        self.query_one("#diff", Static).update(texto)
        cambios.scroll_home(animate=False)
