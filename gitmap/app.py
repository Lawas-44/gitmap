from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Footer, OptionList, Static

from gitmap.datos import Archivo, Commit, Detalle, ErrorGit, leer_detalle, leer_diff
from gitmap.grafo import calcular, dibujar, linea_del_commit


def barra(mas: int, menos: int, maximo: int, ancho: int = 10) -> Text:
    total = mas + menos
    llena = max(1, round(ancho * total / maximo)) if total else 0
    verde = round(llena * mas / total) if total else 0
    texto = Text()
    texto.append("█" * verde, "green")
    texto.append("█" * (llena - verde), "red")
    texto.append("░" * (ancho - llena), "dim")
    return texto


def pintar_lista(commits: list[Commit]) -> list[Text]:
    """Un Text por commit: el trozo de grafo y, junto al ●, sus datos."""
    filas = calcular(commits)
    dibujos = [dibujar(fila) for fila in filas]
    ancho = max(linea.cell_len for dibujo in dibujos for linea in dibujo)

    opciones = []
    for fila, dibujo in zip(filas, dibujos):
        commit = fila.commit
        linea = dibujo[linea_del_commit(fila)]
        linea.append(" " * (ancho - linea.cell_len + 2))
        for ref in commit.refs:
            linea.append(f" {ref} ", "black on yellow")
            linea.append(" ")
        linea.append(commit.asunto)
        linea.append(f"  {commit.autor}", "dim")
        opciones.append(Text("\n").join(dibujo))
    return opciones


def pintar_cabecera(commit: Commit, detalle: Detalle) -> Text:
    texto = Text()
    texto.append(detalle.mensaje + "\n", "bold")
    texto.append(f"{commit.autor} · {commit.fecha} · {commit.hash[:7]}", "dim")
    return texto


def pintar_menu(archivos: tuple[Archivo, ...]) -> list[Text]:
    maximo = max((a.mas + a.menos for a in archivos if a.mas is not None), default=0)
    opciones = []
    for archivo in archivos:
        texto = Text()
        if archivo.mas is None:
            texto.append("binario  ", "dim")
        else:
            texto.append_text(barra(archivo.mas, archivo.menos, maximo))
            texto.append(f" +{archivo.mas}", "green")
            texto.append(f" -{archivo.menos}  ", "red")
        texto.append(archivo.ruta)
        opciones.append(texto)
    return opciones


def pintar_diff(diff: str) -> Text:
    texto = Text()
    for linea in diff.split("\n"):
        if linea.startswith("diff --git"):
            estilo = "bold yellow"
        elif linea.startswith(("+++", "---")):
            estilo = "bold"
        elif linea.startswith("+"):
            estilo = "green"
        elif linea.startswith("-"):
            estilo = "red"
        elif linea.startswith("@@"):
            estilo = "cyan"
        else:
            estilo = ""
        texto.append(linea + "\n", estilo)
    return texto


class GitMap(App):
    CSS = """
    #commits { width: 55%; height: 1fr; text-wrap: nowrap; text-overflow: ellipsis; }
    #panel { width: 45%; }
    #panel > * { border: tall $panel; padding: 0 1; }
    #panel > *:focus { border: tall $accent; }
    #cabecera { height: auto; max-height: 8; }
    #archivos { height: auto; max-height: 35%; text-wrap: nowrap; text-overflow: ellipsis; }
    #cambios { height: 1fr; }
    """
    BINDINGS = [("q", "quit", "Salir"), ("tab", "focus_next", "Cambiar panel")]

    def __init__(self, repo: str, commits: list[Commit]):
        super().__init__()
        self.repo = repo
        self.commits = commits
        self.commit = commits[0]
        self.archivos: tuple[Archivo, ...] = ()

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield OptionList(*pintar_lista(self.commits), id="commits")
            with Vertical(id="panel"):
                with VerticalScroll(id="cabecera"):
                    yield Static(id="mensaje")
                yield OptionList(id="archivos")
                with VerticalScroll(id="cambios"):
                    yield Static(id="diff")
        yield Footer()

    def on_mount(self) -> None:
        lista = self.query_one("#commits", OptionList)
        lista.focus()
        lista.highlighted = 0

    # shortcut: git se llama en el hilo de la interfaz; usar un worker si va lento
    def on_option_list_option_highlighted(self, event) -> None:
        if event.option_list.id == "commits":
            self.mostrar_commit(self.commits[event.option_index])
        else:
            self.mostrar_archivo()

    def mostrar_commit(self, commit: Commit) -> None:
        menu = self.query_one("#archivos", OptionList)
        menu.clear_options()
        self.query_one("#diff", Static).update("")
        self.commit, self.archivos = commit, ()
        try:
            detalle = leer_detalle(self.repo, commit.hash)
        except ErrorGit as error:
            self.query_one("#mensaje", Static).update(
                Text(f"No se pudo leer el commit: {error}", "red"))
            return
        self.archivos = detalle.archivos
        self.query_one("#mensaje", Static).update(pintar_cabecera(commit, detalle))
        menu.add_options(pintar_menu(detalle.archivos))
        if detalle.archivos:
            menu.highlighted = 0

    def mostrar_archivo(self) -> None:
        # se lee la selección actual: un aviso atrasado puede ser de otro commit
        indice = self.query_one("#archivos", OptionList).highlighted
        if indice is None:
            return
        try:
            diff = leer_diff(self.repo, self.commit.hash, self.archivos[indice].original)
            texto = pintar_diff(diff)
        except ErrorGit as error:
            texto = Text(f"No se pudo leer el archivo: {error}", "red")
        self.query_one("#diff", Static).update(texto)
        self.query_one("#cambios", VerticalScroll).scroll_home(animate=False)
