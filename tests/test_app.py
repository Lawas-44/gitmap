import asyncio

from textual.widgets import OptionList, Static

from gitmap.app import GitMap, barra
from gitmap.datos import leer_commits


def test_lista_flechas_y_detalle(repo):
    async def probar():
        app = GitMap(repo, leer_commits(repo))
        async with app.run_test(size=(120, 30)) as pilot:
            lista = app.query_one("#commits", OptionList)
            assert lista.option_count == 4
            assert lista.highlighted == 0
            await pilot.pause()
            assert "Merge login" in str(app.query_one("#detalle", Static).render())
            await pilot.press("down")
            assert lista.highlighted == 1

    asyncio.run(probar())


def test_barra():
    assert barra(12, 3, 15).plain == "█" * 10
    assert barra(0, 0, 15).plain == "░" * 10
    assert barra(1, 0, 1000).plain == "█" + "░" * 9
