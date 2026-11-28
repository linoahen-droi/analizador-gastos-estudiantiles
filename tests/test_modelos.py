"""Pruebas unitarias para los modelos orientados a objetos (Estudiante y Portafolio)."""

from src.modelos.estudiante import CATEGORIAS_GASTO, Estudiante, PortafolioEstudiantes


def _crear_estudiante_base(**kwargs) -> Estudiante:
    gastos = {cat: 50.0 for cat in CATEGORIAS_GASTO}
    gastos["housing"] = 400.0
    gastos["food"] = 200.0
    params = dict(
        id_estudiante=1,
        edad=20,
        genero="Female",
        anio_estudio="Junior",
        carrera="Computer Science",
        ingreso_mensual=1200.0,
        ayuda_financiera=300.0,
        matricula=4000.0,
        gastos=gastos,
        metodo_pago="Debit Card",
    )
    params.update(kwargs)
    return Estudiante(**params)


def test_calculos_financieros_basicos() -> None:
    est = _crear_estudiante_base()
    assert est.ingreso_total == 1500.0
    # housing(400) + food(200) + 7 categorias * 50(350) = 950
    assert est.gasto_mensual == 950.0
    assert est.ahorro_neto == 550.0
    assert est.tasa_ahorro() == 36.67
    cat_top, monto_top = est.categoria_mayor_gasto()
    assert cat_top == "housing"
    assert monto_top == 400.0


def test_caso_borde_ingreso_cero_y_gastos_negativos() -> None:
    gastos = {cat: -100.0 for cat in CATEGORIAS_GASTO}
    gastos["food"] = 120.0
    est = _crear_estudiante_base(
        ingreso_mensual=-50.0,
        ayuda_financiera=0.0,
        gastos=gastos,
    )
    assert est.ingreso_total == 0.0
    assert est.gasto_mensual == 120.0
    assert est.ahorro_neto == -120.0
    assert est.tasa_ahorro() == -100.0


def test_caso_borde_todo_en_cero() -> None:
    gastos = {cat: 0.0 for cat in CATEGORIAS_GASTO}
    est = _crear_estudiante_base(ingreso_mensual=0.0, ayuda_financiera=0.0, gastos=gastos)
    assert est.tasa_ahorro() == 0.0


def test_portafolio_busqueda_y_conteo() -> None:
    est1 = _crear_estudiante_base(id_estudiante=10)
    est2 = _crear_estudiante_base(id_estudiante=20)
    portafolio = PortafolioEstudiantes([est1])
    portafolio.agregar(est2)

    assert portafolio.total() == 2
    assert portafolio.buscar_por_id(20) is est2
    assert portafolio.buscar_por_id(999) is None
