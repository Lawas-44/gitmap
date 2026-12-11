# SPDX-FileCopyrightText: 2026 Lawas-44
# SPDX-License-Identifier: MIT
import asyncio
import subprocess
from pathlib import Path

from textual.widgets import OptionList, Static

from gitmap.app import GitMap, barra, en_espanol, pintar_diff
from gitmap.datos import leer_commits


def test_lista_flechas_y_detalle(repo):
    async def probar():
        app = GitMap(repo, leer_commits(repo))
        async with app.run_test(size=(120, 30)) as pilot:
            lista = app.query_one("#commits", OptionList)
            assert lista.option_count == 4
            assert lista.highlighted == 0
            await pilot.pause()
            assert "Merge login" in str(app.query_one("#mensaje", Static).render())
            await pilot.press("down")
            assert lista.highlighted == 1

    asyncio.run(probar())


def test_barra():
    assert barra(12, 3, 15).plain == "█" * 10
    assert barra(0, 0, 15).plain == "░" * 10
    assert barra(1, 0, 1000).plain == "█" + "░" * 9


def test_menu_cambia_el_diff(repo):
    (Path(repo) / "uno.txt").write_text("primero\n")
    (Path(repo) / "dos.txt").write_text("segundo\n")
    for args in (["add", "."], ["-c", "user.name=Ana", "-c",
                 "user.email=ana@example.com", "commit", "-m", "dos archivos"]):
        subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)

    async def probar():
        app = GitMap(repo, leer_commits(repo))
        async with app.run_test(size=(120, 30)) as pilot:
            await pilot.pause()
            menu = app.query_one("#archivos", OptionList)
            diff = app.query_one("#diff", Static)
            assert menu.option_count == 2
            assert "+segundo" in str(diff.render())
            menu.focus()
            await pilot.press("down")
            await pilot.pause()
            assert "+primero" in str(diff.render())
            assert "+segundo" not in str(diff.render())

    asyncio.run(probar())


def test_diff_numera_y_no_confunde_cabeceras():
    texto = pintar_diff("diff --git a/x b/x\n--- a/x\n+++ b/x\n"
                        "@@ -3,2 +3,2 @@\n--- viejo\n+++ nuevo\n igual").plain
    assert "   3      │--- viejo" in texto
    assert "        3 │+++ nuevo" in texto
    assert "a/x" not in texto


def test_fecha_en_espanol():
    assert en_espanol("1 hour ago") == "hace 1 hora"
    assert en_espanol("2 months ago") == "hace 2 meses"
    assert en_espanol("1 year, 3 months ago") == "hace 1 año y 3 meses"
    assert en_espanol("hace 2 días") == "hace 2 días"


def test_buscar_en_la_interfaz(repo):
    async def probar():
        app = GitMap(repo, leer_commits(repo))
        async with app.run_test(size=(120, 30)) as pilot:
            await pilot.press("slash", *"inicio", "enter")
            lista = app.query_one("#commits", OptionList)
            assert lista.highlighted == 3
            await pilot.press("n")
            assert lista.highlighted == 3

    asyncio.run(probar())
