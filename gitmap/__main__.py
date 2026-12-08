import sys

from gitmap.app import GitMap
from gitmap.datos import ErrorGit, leer_commits, limpiar


def main():
    try:
        commits = leer_commits(".")
    except FileNotFoundError:
        sys.exit("gitmap: git no está instalado.")
    except ErrorGit as error:
        sys.exit(f"gitmap: esto no es un repositorio git.\n{limpiar(str(error))}")
    if not commits:
        sys.exit("gitmap: el repositorio no tiene commits.")
    GitMap(".", commits).run()


if __name__ == "__main__":
    main()
