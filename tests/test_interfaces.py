"""Pruebas de humo de las interfaces web (Streamlit) y de escritorio (Tkinter)."""

from pathlib import Path

import pytest


RAIZ = Path(__file__).resolve().parents[1]


def test_app_streamlit_se_ejecuta_sin_excepciones(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    monkeypatch.chdir(RAIZ)
    app = AppTest.from_file(str(RAIZ / "app_streamlit.py"), default_timeout=90)
    app.run()

    assert not app.exception, [str(e.value) for e in app.exception]
    assert len(app.tabs) == 6
    assert len(app.metric) >= 5
    assert len(app.dataframe) >= 2


def test_app_tkinter_construye_y_actualiza_vistas(monkeypatch: pytest.MonkeyPatch) -> None:
    tkinter = pytest.importorskip("tkinter")
    monkeypatch.chdir(RAIZ)

    try:
        root = tkinter.Tk()
    except tkinter.TclError as exc:  # entorno sin servidor de pantalla
        pytest.skip(f"Tkinter sin display: {exc}")

    try:
        root.withdraw()
        from app_tkinter import AplicacionTk

        app = AplicacionTk(root)
        assert app.portafolio.total() == 120
        assert app.variables_kpi["estudiantes"].get() == "120"

        app.combo_tabla.current(5)
        app.actualizar_tabla()
        assert len(app.tree.get_children()) == 120

        app.entrada_id.delete(0, tkinter.END)
        app.entrada_id.insert(0, "26")
        app.diagnosticar()
        assert "ANÁLITICA INTELIGENTE" in app.texto_diagnostico.get("1.0", tkinter.END)

        app.simular()
        assert "Ganancia por intereses" in app.texto_simulacion.get("1.0", tkinter.END)
        assert len(app._imagenes) == 4
    finally:
        root.destroy()
