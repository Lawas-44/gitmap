# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
import argparse
import sys

from rich.console import Console

from gitmap import __version__, consola
from gitmap.app import GitMap
from gitmap.datos import ErrorGit, git, leer_commits, limpiar

FILTROS = ("rama", "buscar", "autor", "codigo", "desde", "hasta", "archivo")


class Ayuda(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, "uso: ")


def positivo(texto: str) -> int:
    numero = int(texto) if texto.isdigit() else 0
    if numero < 1:
        raise argparse.ArgumentTypeError("debe ser un número mayor que 0")
    return numero


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gitmap", usage="gitmap [opciones] [carpeta]", add_help=False,
        formatter_class=Ayuda,
        description="Ver las ramas, commits y cambios de un repositorio git.",
        epilog="ejemplos:\n"
               "  gitmap                      abre la interfaz\n"
               "  gitmap -m -n 30             imprime el mapa de los últimos 30 commits\n"
               "  gitmap -m -a Ana -b login   busca commits de Ana sobre login\n"
               "  gitmap --ver v1.0           muestra ese commit y sus cambios\n\n"
               "manual completo: man gitmap")
    base = parser.add_argument_group("general")
    base.add_argument("carpeta", nargs="?", default=".", help="repositorio (por defecto, la actual)")
    base.add_argument("-h", "--help", action="help", help="muestra esta ayuda")
    base.add_argument("-V", "--version", action="version", version=f"gitmap {__version__}",
                      help="muestra la versión")
    base.add_argument("--sin-color", action="store_true", help="salida sin colores")

    modos = parser.add_argument_group("modos (imprimen y terminan)").add_mutually_exclusive_group()
    modos.add_argument("-m", "--mapa", action="store_true", help="grafo de ramas y commits")
    modos.add_argument("--ramas", action="store_true", help="tabla de ramas y su estado")
    modos.add_argument("--resumen", action="store_true", help="estadísticas del repositorio")
    modos.add_argument("--ver", metavar="COMMIT", help="un commit y sus cambios")

    filtros = parser.add_argument_group("filtros")
    filtros.add_argument("-b", "--buscar", metavar="TEXTO", help="texto en el mensaje")
    filtros.add_argument("-a", "--autor", metavar="NOMBRE", help="nombre o correo del autor")
    filtros.add_argument("-c", "--codigo", metavar="TEXTO", help="texto añadido o quitado en archivos")
    filtros.add_argument("-f", "--archivo", metavar="RUTA", help="commits que tocan esa ruta")
    filtros.add_argument("-r", "--rama", metavar="RAMA", help="solo esa rama o tag")
    filtros.add_argument("--desde", metavar="FECHA", help='p. ej. 2026-01-31 o "2 weeks ago"')
    filtros.add_argument("--hasta", metavar="FECHA", help="fecha final")
    filtros.add_argument("-n", "--limite", metavar="N", type=positivo, help="máximo de commits (500)")
    return parser


def main(argv=None):
    parser = crear_parser()
    args = parser.parse_args(argv)
    filtros = {nombre: getattr(args, nombre) for nombre in FILTROS if getattr(args, nombre)}
    if (args.ramas or args.ver) and (filtros or args.limite):
        parser.error("--ramas y --ver no admiten filtros")
    repo = args.carpeta
    salida = Console(color_system=None) if args.sin_color else Console()

    try:
        try:
            git(repo, "rev-parse", "--git-dir")
        except ErrorGit as error:
            sys.exit(f"gitmap: esto no es un repositorio git.\n{limpiar(str(error))}")
        if not leer_commits(repo, 1):
            sys.exit("gitmap: el repositorio no tiene commits.")

        if args.ver:
            consola.ver(salida, repo, args.ver)
        elif args.ramas:
            consola.ramas(salida, repo)
        elif args.resumen:
            if not consola.resumen(salida, repo, filtros):
                sys.exit("gitmap: ningún commit coincide.")
        else:
            commits = leer_commits(repo, args.limite or 500, **filtros)
            if not commits:
                sys.exit("gitmap: ningún commit coincide.")
            if args.mapa:
                consola.mapa(salida, repo, commits)
            else:
                texto = " ".join(f"{nombre}={limpiar(v)}" for nombre, v in filtros.items())
                GitMap(repo, commits, texto).run()
    except FileNotFoundError:
        sys.exit("gitmap: git no está instalado.")
    except ErrorGit as error:
        sys.exit(f"gitmap: {limpiar(str(error)).strip()}")


if __name__ == "__main__":
    main()
