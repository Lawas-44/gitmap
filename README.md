# gitmap

**Entiende un repositorio de git de un vistazo, sin salir de la terminal.**

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-7aa2f7) ![Linux](https://img.shields.io/badge/plataforma-Linux%20%7C%20WSL-9ece6a)

![Interfaz de gitmap: grafo de ramas, archivos del commit y diff](docs/img/interfaz.png)

- Grafo de ramas, merges y tags con colores
- Cambios de cada commit, archivo por archivo
- Búsqueda por mensaje, autor, código, archivo o fecha
- Solo lectura: nunca modifica tu repositorio

## Instalación

Necesitas git 2.31+.

**Fedora** (43 o posterior), **Rocky Linux, AlmaLinux y RHEL** (9 y 10):

```bash
sudo dnf copr enable lawas44/gitmap
sudo dnf install gitmap
```

**Cualquier distribución**, con [pipx](https://pipx.pypa.io):

```bash
pipx install git+https://github.com/Lawas-44/gitmap.git
```

## Uso

Dentro de cualquier repositorio:

```bash
gitmap                   # interfaz interactiva
gitmap -m                # mapa en la terminal
gitmap --ramas           # qué ramas faltan por unir
gitmap --resumen         # estadísticas
gitmap --ver v1.0        # un commit y sus cambios
gitmap -a Ana -b login   # filtrar por autor y mensaje
```

Todas las opciones: `gitmap --help` o `man gitmap`.

### `gitmap -m`

![Mapa de ramas impreso en la terminal](docs/img/mapa.png)

### `gitmap --ramas` y `gitmap --resumen`

![Tabla de ramas y estadísticas del repositorio](docs/img/informes.png)

## Teclas

| Tecla | Acción |
|---|---|
| `↑` `↓` | Elegir commit o archivo |
| `Tab` | Cambiar de panel |
| `/` y `n` | Buscar y saltar al siguiente |
| `q` | Salir |

Símbolos: `●` commit · `◆` merge · `★` rama actual · `⚑` tag · `☁` rama remota

## Probarlo sin tu código

```bash
git clone https://github.com/Lawas-44/gitmap.git
cd gitmap
bash demo/crear_demo.sh
gitmap ~/gitmap-demo
```

## Desarrollo

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e . pytest
pytest
```
