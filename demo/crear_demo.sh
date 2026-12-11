#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
# Crea un repositorio de mentira con ramas, merges y tags para probar gitmap.
set -euo pipefail

destino="${1:-$HOME/gitmap-demo}"
if [ -e "$destino" ]; then
  echo "Ya existe $destino: bórralo o indica otra carpeta." >&2
  exit 1
fi

git init -q -b main "$destino"
cd "$destino"
git config user.name demo
git config user.email demo@example.com
git config commit.gpgsign false
git config tag.gpgsign false

ahora=$(date +%s)
fecha() { export GIT_AUTHOR_DATE="@$((ahora - $1 * 3600))" GIT_COMMITTER_DATE="@$((ahora - $1 * 3600))"; }
quien() { export GIT_AUTHOR_NAME="$1" GIT_COMMITTER_NAME="$1"; }
commit() { quien "$1"; fecha "$2"; git add -A; git commit -q -m "$3"; }
unir() { quien "$1"; fecha "$2"; git merge -q --no-ff "$3" -m "Merge $3 en $(git branch --show-current)"; }

mkdir src docs
printf '# Tienda\n\nProyecto de ejemplo.\n' > README.md
printf 'def main():\n    print("tienda")\n' > src/app.py
commit Ana 400 "Inicio del proyecto"

printf 'PRODUCTOS = ["pan", "leche"]\n' > src/productos.py
commit Ana 370 "Añade catálogo de productos"

git switch -q -c feature/login
printf 'def login(usuario, clave):\n    pass\n' > src/auth.py
commit Luis 340 "Esqueleto del login"

git switch -q main
printf '\n## Instalar\n\n    pip install .\n' >> README.md
commit Ana 320 "Explica cómo instalar"

git switch -q feature/login
printf 'def login(usuario, clave):\n    if not clave:\n        raise ValueError("falta la clave")\n    return usuario == "admin"\n' > src/auth.py
commit Luis 300 "Valida la clave"

git switch -q -c feature/carrito main
printf 'class Carrito:\n    def __init__(self):\n        self.items = []\n' > src/carrito.py
commit Marta 290 "Crea el carrito"

git switch -q main
unir Ana 260 feature/login

git switch -q feature/carrito
printf '\n    def agregar(self, producto):\n        self.items.append(producto)\n\n    def total(self):\n        return len(self.items)\n' >> src/carrito.py
commit Marta 230 "Agrega productos y total"

git switch -q main
quien Ana; fecha 220; git tag -a v1.0 -m "Primera versión"

git switch -q -c hotfix/clave
sed -i 's/if not clave:/if not clave or len(clave) < 8:/' src/auth.py
commit Luis 200 "Corrige: exige claves de 8 caracteres"
git switch -q main
unir Ana 190 hotfix/clave

git switch -q feature/carrito
unir Marta 170 main
printf '\n    def quitar(self, producto):\n        self.items.remove(producto)\n' >> src/carrito.py
printf '# Carrito\n\nGuarda los productos elegidos.\n' > docs/carrito.md
commit Marta 150 "Permite quitar productos y lo documenta"

git switch -q main
printf 'PRODUCTOS = {\n    "pan": 1.20,\n    "leche": 0.95,\n    "huevos": 2.40,\n}\n' > src/productos.py
commit Pedro 130 "Pone precios a los productos"
unir Ana 100 feature/carrito

printf '\x89PNG\r\n\x1a\n\x00\x00demo' > docs/logo.png
commit Pedro 80 "Añade el logo"
quien Ana; fecha 75; git tag -a v1.1 -m "Carrito"
git update-ref refs/remotes/origin/main HEAD

git switch -q -c feature/pagos
printf 'def cobrar(total):\n    return f"cobrado {total:.2f} EUR"\n' > src/pagos.py
commit Marta 48 "Primer cobro de prueba"
printf '\ndef reembolsar(total):\n    return f"devuelto {total:.2f} EUR"\n' >> src/pagos.py
commit Marta 20 "Añade reembolsos"

git switch -q -c feature/tema-oscuro main
printf 'FONDO = "#1a1b26"\nTEXTO = "#c0caf5"\n' > src/tema.py
commit Pedro 30 "Empieza el tema oscuro"

git switch -q main
sed -i 's/print("tienda")/print("tienda v1.2")/' src/app.py
rm docs/carrito.md
printf '\nEl carrito se describe en el código.\n' >> README.md
commit Ana 5 "Prepara la versión 1.2"

echo "Listo: cd $destino && gitmap"
