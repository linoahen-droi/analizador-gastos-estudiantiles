"""Punto de entrada principal del Analizador de Gastos Estudiantiles y Ahorro.

Integra los paradigmas Orientado a Objetos, Funcional y Lógico junto con
Pandas, NumPy y Matplotlib en una aplicación ejecutable en modo automático
o mediante un menú interactivo en consola.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.analisis.estadisticas_np import calcular_metricas_numpy, proyectar_ahorro_compuesto
from src.analisis.recomendador_inteligente import evaluar_cohorte, evaluar_estudiante
from src.analisis.procesador_pd import (
    enriquecer_dataframe,
    filtrar_dataframe,
    resumen_por_anio,
    resumen_por_carrera,
    resumen_por_metodo_pago,
    tabla_gastos_por_categoria,
)
from src.datos.cargador import cargar_csv_estudiantes, generar_dataset_ejemplo
from src.modelos.estudiante import CATEGORIAS_GASTO, Estudiante, PortafolioEstudiantes
from src.paradigmas.funcional import (
    calcular_resumen_reduce,
    crear_filtro_carrera,
    es_ahorro_saludable,
    es_deficit,
    extraer_top_ahorradores,
    filtrar_estudiantes,
    ordenar_por_metrica,
)
from src.paradigmas.logico import MotorInferenciaFinanciera
from src.visualizacion.graficos import generar_todos_los_graficos
from src.visualizacion.tablas_consola import (
    exportar_reportes,
    formatear_diagnostico,
    formatear_metricas_numpy,
    formatear_reporte_carga,
    imprimir_titulo,
)
from src.utils.logging_config import configurar_logging


RUTA_DATASET_DEFECTO = Path("data/student_spending.csv")


def inicializar_datos(ruta_csv: Path) -> tuple:
    """Asegura la existencia del CSV y carga DataFrame, portafolio y diagnóstico."""
    if not ruta_csv.exists():
        print(f"Dataset no encontrado en '{ruta_csv}'. Generando muestra inicial...")
        generar_dataset_ejemplo(ruta_csv, cantidad=120, semilla=42)

    df_base, portafolio, reporte_carga = cargar_csv_estudiantes(ruta_csv)
    df = enriquecer_dataframe(df_base)
    motor = MotorInferenciaFinanciera()
    diagnosticos = motor.diagnosticar_lote(portafolio.estudiantes)
    informe_riesgo = evaluar_cohorte(portafolio.estudiantes, df)
    return df, portafolio, reporte_carga, motor, diagnosticos, informe_riesgo


def ejecutar_analisis_automatico(ruta_csv: Path) -> None:
    """Ejecuta el flujo completo de análisis, tablas, gráficos y exportación."""
    df, portafolio, reporte_carga, motor, diagnosticos, informe_riesgo = inicializar_datos(ruta_csv)
    estudiantes = portafolio.estudiantes

    imprimir_titulo("1. CARGA Y VALIDACIÓN DEL DATASET")
    print(formatear_reporte_carga(reporte_carga))

    imprimir_titulo("2. MÉTRICAS ESTADÍSTICAS CON NUMPY Y PARADIGMA FUNCIONAL")
    metricas_np = calcular_metricas_numpy(df)
    resumen_func = calcular_resumen_reduce(estudiantes)
    print(formatear_metricas_numpy(metricas_np))
    print("\nAcumulados vía map + reduce (lambda):")
    print(
        f"  Ingresos totales: ${resumen_func['ingresos_totales']:.2f} | "
        f"Gastos totales: ${resumen_func['gastos_totales']:.2f} | "
        f"Ahorro neto global: ${resumen_func['ahorro_neto_total']:.2f}"
    )

    imprimir_titulo("3. TABLAS ANALÍTICAS CON PANDAS")
    tabla_cat = tabla_gastos_por_categoria(df)
    res_carrera = resumen_por_carrera(df)
    res_anio = resumen_por_anio(df)
    res_pago = resumen_por_metodo_pago(df)

    print("Gasto por categoría:")
    print(tabla_cat.to_string(index=False))
    print("\nResumen por carrera:")
    print(res_carrera.to_string(index=False))
    print("\nResumen por año académico:")
    print(res_anio.to_string(index=False))
    print("\nResumen por método de pago:")
    print(res_pago.to_string(index=False))

    imprimir_titulo("4. FILTROS Y ORDENAMIENTO FUNCIONAL (LAMBDA)")
    en_def = filtrar_estudiantes(estudiantes, es_deficit)
    saludables = filtrar_estudiantes(estudiantes, es_ahorro_saludable)
    print(f"Estudiantes en déficit (< $0): {len(en_def)}")
    print(f"Estudiantes con ahorro saludable (>= 20%): {len(saludables)}")
    print("\nTop 5 ahorradores (filter + sorted + map):")
    for item in extraer_top_ahorradores(estudiantes, n=5):
        print(
            f"  ID #{item['id_estudiante']} | {item['carrera']} ({item['anio']}) | "
            f"Ahorro: ${item['ahorro_neto']:.2f} ({item['tasa_ahorro_pct']:.2f}%)"
        )

    imprimir_titulo("5. EJEMPLOS DE DIAGNÓSTICO LÓGICO Y RECOMENDACIONES")
    peores = ordenar_por_metrica(estudiantes, lambda e: e.ahorro_neto, descendente=False)[:2]
    mejores = ordenar_por_metrica(estudiantes, lambda e: e.ahorro_neto, descendente=True)[:1]
    for est in peores + mejores:
        print(formatear_diagnostico(est, motor.diagnosticar(est)))
        print("-" * 78)

    imprimir_titulo("5.B ANALÍTICA INTELIGENTE: RIESGO, ANOMALÍAS Y PLAN DE ACCIÓN")
    print(f"Riesgo promedio del grupo: {informe_riesgo.riesgo_promedio:.1f}/100")
    print(f"Distribución por nivel: {informe_riesgo.distribucion_riesgo}")
    print(f"Ahorro potencial mensual detectado: ${informe_riesgo.ahorro_potencial_total:.2f}")
    print("\nConclusiones:")
    for conclusion in informe_riesgo.recomendaciones_globales():
        print(f"  - {conclusion}")
    perfiles_destacados = sorted(
        informe_riesgo.perfiles, key=lambda p: p.puntaje_riesgo, reverse=True
    )[:2]
    print("\nPlanes de acción prioritarios:")
    for perfil in perfiles_destacados:
        print(f"  {perfil.resumen()}")
        for accion in perfil.plan_accion[:3]:
            print(
                f"    [{accion.orden}] {accion.codigo} {accion.titulo} | "
                f"Impacto ${accion.impacto_usd_mensual:.2f}/mes | Esfuerzo {accion.esfuerzo}"
            )

    rutas_graficos = generar_todos_los_graficos(df, tabla_cat, res_carrera)
    rutas_reportes = exportar_reportes(
        df_enriquecido=df,
        resumen_carrera=res_carrera,
        tabla_categorias=tabla_cat,
        diagnosticos=diagnosticos,
        metricas_np=metricas_np,
        resumen_funcional=resumen_func,
        informe_riesgo=informe_riesgo,
    )

    imprimir_titulo("6. ARCHIVOS GENERADOS")
    for ruta in rutas_graficos + rutas_reportes:
        print(f"  -> {ruta}")


def _leer_float_seguro(mensaje: str, defecto: float = 0.0) -> float:
    """Lee un número decimal positivo desde consola manejando entradas inválidas."""
    texto = input(mensaje).strip()
    if not texto:
        return defecto
    try:
        return max(0.0, float(texto))
    except ValueError:
        print(f"Entrada no válida; se asigna ${defecto:.2f}.")
        return defecto


def ejecutar_menu_interactivo(ruta_csv: Path) -> None:
    """Ejecuta un menú interactivo en consola usando bucle while y condicionales."""
    df, portafolio, reporte_carga, motor, diagnosticos, informe_riesgo = inicializar_datos(ruta_csv)

    while True:
        imprimir_titulo("MENÚ - ANALIZADOR DE GASTOS ESTUDIANTILES Y AHORRO")
        print(
            "1. Ver resumen general, carga y métricas NumPy\n"
            "2. Ver tablas por categoría, carrera, año y método de pago\n"
            "3. Filtrar estudiantes (carrera, año o solo en déficit)\n"
            "4. Consultar diagnóstico lógico de un estudiante por ID\n"
            "5. Analizar un nuevo estudiante personalizado\n"
            "6. Simular proyección de ahorro a 12 meses (NumPy)\n"
            "7. Generar gráficos (PNG) y exportar reportes (CSV/TXT)\n"
            "8. Ver analítica inteligente de riesgo de la cohorte\n"
            "9. Ver plan de acción personalizado de un estudiante\n"
            "0. Salir"
        )
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            print(formatear_reporte_carga(reporte_carga))
            print()
            print(formatear_metricas_numpy(calcular_metricas_numpy(df)))
        elif opcion == "2":
            print("\n--- Categorías ---")
            print(tabla_gastos_por_categoria(df).to_string(index=False))
            print("\n--- Por Carrera ---")
            print(resumen_por_carrera(df).to_string(index=False))
            print("\n--- Por Año ---")
            print(resumen_por_anio(df).to_string(index=False))
            print("\n--- Por Método de Pago ---")
            print(resumen_por_metodo_pago(df).to_string(index=False))
        elif opcion == "3":
            carrera = input("Carrera (Enter para todas): ").strip() or None
            anio = input("Año académico (Enter para todos): ").strip() or None
            solo_def = input("¿Solo en déficit? (s/n): ").strip().lower() == "s"
            sub_df = filtrar_dataframe(df, carrera=carrera, anio=anio, solo_deficit=solo_def)
            print(f"\nRegistros coincidentes: {len(sub_df)}")
            if not sub_df.empty:
                cols = ["major", "year_in_school", "ingreso_total", "gasto_mensual", "ahorro_neto", "estado_financiero"]
                print(sub_df[cols].head(15).to_string(index=False))
            if carrera:
                est_carrera = filtrar_estudiantes(portafolio.estudiantes, crear_filtro_carrera(carrera))
                res_f = calcular_resumen_reduce(est_carrera)
                print(f"\nResumen funcional para '{carrera}': {res_f}")
        elif opcion == "4":
            id_txt = input(f"Ingrese ID de estudiante (1-{portafolio.total()}): ").strip()
            if id_txt.isdigit():
                est = portafolio.buscar_por_id(int(id_txt))
                if est:
                    print("\n" + formatear_diagnostico(est, motor.diagnosticar(est)))
                else:
                    print("No existe un estudiante con ese ID.")
            else:
                print("Debe ingresar un número entero válido.")
        elif opcion == "5":
            carrera = input("Carrera (ej. Computer Science): ").strip() or "General"
            anio = input("Año (Freshman/Sophomore/Junior/Senior): ").strip() or "Freshman"
            metodo = input("Método de pago (Debit Card/Credit Card/Cash): ").strip() or "Debit Card"
            ingreso = _leer_float_seguro("Ingreso mensual (USD): ", 800.0)
            ayuda = _leer_float_seguro("Ayuda financiera/beca mensual (USD): ", 0.0)
            gastos = {
                cat: _leer_float_seguro(f"Gasto en {cat} (USD): ", 0.0)
                for cat in CATEGORIAS_GASTO
            }
            nuevo = Estudiante(
                id_estudiante=portafolio.total() + 1,
                edad=20,
                genero="No especificado",
                anio_estudio=anio,
                carrera=carrera,
                ingreso_mensual=ingreso,
                ayuda_financiera=ayuda,
                matricula=0.0,
                gastos=gastos,
                metodo_pago=metodo,
            )
            print("\n" + formatear_diagnostico(nuevo, motor.diagnosticar(nuevo)))
        elif opcion == "6":
            cuota = _leer_float_seguro("Monto mensual a ahorrar (USD): ", 150.0)
            proy = proyectar_ahorro_compuesto(cuota, meses=12, tasa_anual=0.05)
            if not proy["meses"]:
                print("Ingrese un monto mayor a 0 para simular.")
            else:
                for mes, sin_int, con_int in zip(proy["meses"], proy["sin_interes"], proy["con_interes"]):
                    print(f"Mes {mes:2d}: Sin interés = ${sin_int:8.2f} | Con interés 5% = ${con_int:8.2f}")
                print(f"Ganancia adicional por intereses: ${proy['ganancia_intereses']:.2f}")
        elif opcion == "7":
            tabla_cat = tabla_gastos_por_categoria(df)
            res_carrera = resumen_por_carrera(df)
            rutas_g = generar_todos_los_graficos(df, tabla_cat, res_carrera)
            rutas_r = exportar_reportes(
                df,
                res_carrera,
                tabla_cat,
                diagnosticos,
                calcular_metricas_numpy(df),
                calcular_resumen_reduce(portafolio.estudiantes),
                informe_riesgo=informe_riesgo,
            )
            print("Archivos generados correctamente:")
            for r in rutas_g + rutas_r:
                print(f"  -> {r}")
        elif opcion == "8":
            print(f"Riesgo promedio del grupo: {informe_riesgo.riesgo_promedio:.1f}/100")
            print(f"Distribución por nivel: {informe_riesgo.distribucion_riesgo}")
            print(f"Ahorro potencial mensual: ${informe_riesgo.ahorro_potencial_total:.2f}")
            print("\nConclusiones:")
            for conclusion in informe_riesgo.recomendaciones_globales():
                print(f"  - {conclusion}")
            print("\nPerfiles con mayor riesgo:")
            for perfil in sorted(informe_riesgo.perfiles, key=lambda p: p.puntaje_riesgo, reverse=True)[:10]:
                print(f"  {perfil.resumen()}")
        elif opcion == "9":
            id_txt = input(f"Ingrese ID de estudiante (1-{portafolio.total()}): ").strip()
            est = portafolio.buscar_por_id(int(id_txt)) if id_txt.isdigit() else None
            if est is None:
                print("Debe ingresar un ID válido de estudiante.")
            else:
                perfil = evaluar_estudiante(est, df)
                print(f"\n{perfil.resumen()}")
                print(f"Factores de riesgo: {perfil.factores}")
                print(f"Meta mensual sugerida: ${perfil.meta_ahorro_mensual:.2f}")
                print(f"Fondo de emergencia ({perfil.fondo_emergencia_objetivo:.2f}): {perfil.meses_para_fondo} meses")
                print("\nPlan de acción (ordenado por impacto):")
                for accion in perfil.plan_accion:
                    print(
                        f"  [{accion.orden}] {accion.codigo} {accion.titulo} | "
                        f"${accion.impacto_usd_mensual:.2f}/mes | Esfuerzo {accion.esfuerzo}"
                    )
                    print(f"      {accion.descripcion}")
                if perfil.anomalias:
                    print("\nAnomalías detectadas:")
                    for anomalia in perfil.anomalias:
                        print(
                            f"  - {anomalia.categoria_legible}: ${anomalia.monto:.2f} "
                            f"vs esperado ${anomalia.esperado:.2f} ({anomalia.tipo})"
                        )
        elif opcion == "0":
            print("¡Hasta pronto!")
            break
        else:
            print("Opción no reconocida. Intente nuevamente.")


def main() -> None:
    """Parsea argumentos CLI y selecciona el modo de ejecución."""
    configurar_logging()
    parser = argparse.ArgumentParser(
        description="Analizador de gastos estudiantiles y ahorro con recomendaciones."
    )
    parser.add_argument(
        "--archivo",
        type=Path,
        default=RUTA_DATASET_DEFECTO,
        help="Ruta al archivo CSV del dataset.",
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Ejecuta el análisis completo automáticamente y genera tablas, gráficos y reportes.",
    )
    args = parser.parse_args()

    if args.auto:
        ejecutar_analisis_automatico(args.archivo)
    else:
        ejecutar_menu_interactivo(args.archivo)


if __name__ == "__main__":
    main()
