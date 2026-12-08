import re, subprocess
from dataclasses import dataclass

@dataclass(frozen=True)
class Commit:
  hash: str
  padres: tuple[str, ...]
  autor: str
  fecha: str
  refs: tuple[str, ...]
  asunto: str

class ErrorGit(Exception):
  pass

def git(repo: str, *args: str) -> str:
  resultado = subprocess.run(
    ["git", "-C", repo, *args],
    capture_output=True, encoding="utf-8", errors="replace"
  )
  if resultado.returncode != 0:
    raise ErrorGit(resultado.stderr)
  return resultado.stdout

_CONTROL = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f]")

def limpiar(texto: str) -> str:
  return _CONTROL.sub("", texto.replace("\t", "    "))
  
def leer_commits(repo: str, limite: int = 500) -> list[Commit]:
  salida = git(
    repo, "log", "-z", "--exclude=refs/stash", "--all", "--topo-order",
    "--no-color", "--no-show-signature", f"-n{limite}",
    "--format=%H%x1f%P%x1f%an%x1f%ar%x1f%D%x1f%s",
  )
  commits = []
  for registro in salida.split("\0"):
    if not registro:
      continue
    hash, padres, autor, fecha, refs, asunto = registro.split("\x1f")
    commits.append(Commit(
      hash=hash,
      padres=tuple(padres.split()),
      autor=limpiar(autor),
      fecha=fecha,
      refs=tuple(limpiar(r) for r in refs.split(", ") if r),
      asunto=limpiar(asunto),
      ))
  return commits

@dataclass(frozen=True)
class Archivo:
  ruta: str            # limpia, para mostrar
  mas: int | None      # None si es binario
  menos: int | None
  original: str        # tal cual la da git, para volver a pedírsela

@dataclass(frozen=True)
class Detalle:
  mensaje: str
  archivos: tuple[Archivo, ...]

def _show(repo: str, hash: str, *args: str, rutas: tuple[str, ...] = ()) -> str:
  # --no-ext-diff y --no-textconv: un repo ajeno no puede ejecutar programas
  return git(
    repo, "show", "--no-color", "--no-show-signature", "--no-renames",
    "--no-ext-diff", "--no-textconv", "--diff-merges=first-parent",
    *args, hash, "--", *rutas,
  )

def leer_detalle(repo: str, hash: str) -> Detalle:
  mensaje = git(repo, "show", "-s", "--no-show-signature", "--format=%B", hash)

  archivos = []
  for registro in _show(repo, hash, "--format=", "--numstat", "-z").split("\0"):
    registro = registro.strip("\n")
    if not registro:
      continue
    mas, menos, ruta = registro.split("\t", 2)
    archivos.append(Archivo(
      ruta=limpiar(ruta),
      mas=None if mas == "-" else int(mas),
      menos=None if menos == "-" else int(menos),
      original=ruta,
    ))
  return Detalle(limpiar(mensaje).strip(), tuple(archivos))

def leer_diff(repo: str, hash: str, ruta: str, max_lineas: int = 2000) -> str:
  # top: la ruta parte de la raíz del repo; literal: un * en el nombre no es comodín
  salida = _show(repo, hash, "--format=", "--patch", rutas=(f":(top,literal){ruta}",))
  lineas = limpiar(salida).strip("\n").split("\n")
  if len(lineas) > max_lineas:
    lineas = lineas[:max_lineas] + [f"… diff cortado a {max_lineas} líneas"]
  return "\n".join(lineas)
