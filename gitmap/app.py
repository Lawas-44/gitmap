from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll
from textual.widgets import Footer, OptionList, Static

from gitmap.datos import Commit, Detalle, ErrorGit, leer_detalle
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


def pintar_detalle(commit: Commit, detalle: Detalle) -> Text:
    texto = Text()
    texto.append(detalle.mensaje + "\n", "bold")
    texto.append(f"{commit.autor} · {commit.fecha} · {commit.hash[:7]}\n\n", "dim")

    maximo = max((a.mas + a.menos for a in detalle.archivos if a.mas is not None),
                 default=0)
    for archivo in detalle.archivos:
        texto.append(f"{archivo.ruta}  ")
        if archivo.mas is None:
            texto.append("binario\n", "dim")
            continue
        texto.append(f"+{archivo.mas}", "green")
        texto.append(f" -{archivo.menos}  ", "red")
        texto.append_text(barra(archivo.mas, archivo.menos, maximo))
        texto.append("\n")
    texto.append("\n")

    for linea in detalle.diff.split("\n"):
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
    VerticalScroll { width: 45%; border: tall $panel; padding: 0 1; }
    VerticalScroll:focus { border: tall $accent; }
    """
    BINDINGS = [("q", "quit", "Salir"), ("tab", "focus_next", "Cambiar panel")]

    def __init__(self, repo: str, commits: list[Commit]):
        super().__init__()
        self.repo = repo
        self.commits = commits

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield OptionList(*pintar_lista(self.commits), id="commits")
            with VerticalScroll():
                yield Static(id="detalle")
        yield Footer()

    def on_mount(self) -> None:
        lista = self.query_one("#commits", OptionList)
        lista.focus()
        lista.highlighted = 0

    def on_option_list_option_highlighted(self, event) -> None:
        commit = self.commits[event.option_index]
        # shortcut: git se llama en el hilo de la interfaz; usar un worker si va lento
        try:
            texto = pintar_detalle(commit, leer_detalle(self.repo, commit.hash))
        except ErrorGit as error:
            texto = Text(f"No se pudo leer el commit: {error}", "red")
        self.query_one("#detalle", Static).update(texto)
        self.query_one(VerticalScroll).scroll_home(animate=False)
