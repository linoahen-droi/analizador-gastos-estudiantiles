r"""Interfaz gráfica de escritorio (Tkinter) del analizador financiero.

Ejecutar desde Visual Studio Code:
    .\.venv\Scripts\python.exe app_tkinter.py

Ofrece cinco pestañas: Resumen, Tablas, Diagnóstico, Gráficos y Simulador,
reutilizando el mismo núcleo analítico que la consola y la plataforma web.
"""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image, ImageTk

from main import RUTA_DATASET_DEFECTO, inicializar_datos
from src.analisis.estadisticas_np import calcular_metricas_numpy, proyectar_ahorro_compuesto
from src.analisis.procesador_pd import (
    resumen_por_anio,
    resumen_por_carrera,
    resumen_por_metodo_pago,
    tabla_gastos_por_categoria,
)
from src.analisis.recomendador_inteligente import evaluar_estudiante
from src.datos.cargador import generar_dataset_ejemplo
from src.paradigmas.funcional import calcular_resumen_reduce
from src.visualizacion.graficos import generar_todos_los_graficos
from src.visualizacion.tablas_consola import formatear_diagnostico
from src.utils.logging_config import configurar_logging


class AplicacionTk:
    """Ventana principal de la aplicación de escritorio."""

    def __init__(self, root: tk.Tk, ruta_csv: Path = RUTA_DATASET_DEFECTO) -> None:
        self.root = root
        self.ruta_csv = Path(ruta_csv)
        self.datos: tuple = ()
        self._imagenes: dict[str, ImageTk.PhotoImage] = {}

        self.root.title("FinSight · Analítica de Gastos Estudiantiles")
        self.root.geometry("1280x820")
        self.root.minsize(1024, 680)
        self.root.configure(bg="#F8FAFC")

        self._aplicar_estilo()
        self._construir_menu()
        self._construir_interfaz()
        self.cargar_datos(self.ruta_csv, generar_si_falta=True)

    def _aplicar_estilo(self) -> None:
        """Aplica un tema corporativo claro con acentos azules (ttk 'clam')."""
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(".", background="#F8FAFC", foreground="#0F172A", font=("Segoe UI", 10))
        estilo.configure("TFrame", background="#F8FAFC")
        estilo.configure("TLabel", background="#F8FAFC", foreground="#0F172A")
        estilo.configure("TLabelframe", background="#FFFFFF", bordercolor="#E2E8F0")
        estilo.configure("TLabelframe.Label", background="#FFFFFF", foreground="#1D4ED8", font=("Segoe UI", 10, "bold"))
        estilo.configure("TButton", background="#1D4ED8", foreground="#FFFFFF", borderwidth=0, padding=(12, 7), font=("Segoe UI", 10, "bold"))
        estilo.map("TButton", background=[("active", "#1E40AF")], foreground=[("active", "#FFFFFF")])
        estilo.configure("Header.TFrame", background="#0F172A")
        estilo.configure("Header.TLabel", background="#0F172A", foreground="#FFFFFF", font=("Segoe UI", 17, "bold"))
        estilo.configure("SubHeader.TLabel", background="#0F172A", foreground="#93C5FD", font=("Segoe UI", 9))
        estilo.configure("Status.TLabel", background="#0F172A", foreground="#CBD5E1", font=("Segoe UI", 9))
        estilo.configure("TNotebook", background="#F8FAFC", borderwidth=0)
        estilo.configure(
            "TNotebook.Tab",
            background="#E2E8F0",
            foreground="#475569",
            padding=(16, 9),
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
        )
        estilo.map("TNotebook.Tab", background=[("selected", "#1D4ED8")], foreground=[("selected", "#FFFFFF")])
        estilo.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF", foreground="#0F172A", rowheight=25)
        estilo.configure("Treeview.Heading", background="#EEF2FF", foreground="#1E3A8A", font=("Segoe UI", 9, "bold"))

    # ------------------------------------------------------------------ menú
    def _construir_menu(self) -> None:
        barra = tk.Menu(self.root)
        self.root.config(menu=barra)

        menu_archivo = tk.Menu(barra, tearoff=0)
        menu_archivo.add_command(label="Abrir CSV...", command=self.seleccionar_csv)
        menu_archivo.add_command(label="Generar dataset de ejemplo", command=self.generar_ejemplo)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.root.quit)
        barra.add_cascade(label="Archivo", menu=menu_archivo)

        menu_ayuda = tk.Menu(barra, tearoff=0)
        menu_ayuda.add_command(label="Acerca de...", command=self.mostrar_acerca)
        barra.add_cascade(label="Ayuda", menu=menu_ayuda)

    def _construir_interfaz(self) -> None:
        contenedor = ttk.Frame(self.root, padding=12)
        contenedor.pack(fill=tk.BOTH, expand=True)

        cabecera = ttk.Frame(contenedor, style="Header.TFrame", padding=(20, 14))
        cabecera.pack(fill=tk.X, pady=(0, 12))
        titulo_bloque = ttk.Frame(cabecera, style="Header.TFrame")
        titulo_bloque.pack(side=tk.LEFT)
        ttk.Label(titulo_bloque, text="FinSight", style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(
            titulo_bloque,
            text="ANALÍTICA DE GASTOS ESTUDIANTILES · PROYECTO FINAL",
            style="SubHeader.TLabel",
        ).pack(anchor=tk.W)
        self.etiqueta_estado = ttk.Label(cabecera, text="Sin datos", style="Status.TLabel")
        self.etiqueta_estado.pack(side=tk.RIGHT)

        self.notebook = ttk.Notebook(contenedor)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.pestana_resumen = ttk.Frame(self.notebook, padding=10)
        self.pestana_tablas = ttk.Frame(self.notebook, padding=10)
        self.pestana_diagnostico = ttk.Frame(self.notebook, padding=10)
        self.pestana_graficos = ttk.Frame(self.notebook, padding=10)
        self.pestana_simulador = ttk.Frame(self.notebook, padding=10)

        for pestana, texto in (
            (self.pestana_resumen, " Resumen "),
            (self.pestana_tablas, " Tablas "),
            (self.pestana_diagnostico, " Diagnóstico "),
            (self.pestana_graficos, " Gráficos "),
            (self.pestana_simulador, " Simulador "),
        ):
            self.notebook.add(pestana, text=texto)

        self._construir_resumen()
        self._construir_tablas()
        self._construir_diagnostico()
        self._construir_graficos()
        self._construir_simulador()

    def _construir_resumen(self) -> None:
        marco = ttk.LabelFrame(self.pestana_resumen, text="Indicadores generales", padding=10)
        marco.pack(fill=tk.X)
        self.variables_kpi: dict[str, tk.StringVar] = {}
        nombres = [
            ("estudiantes", "Estudiantes"),
            ("ingreso", "Ingreso promedio"),
            ("ahorro", "Ahorro promedio"),
            ("deficit", "% en déficit"),
            ("riesgo", "Riesgo promedio"),
        ]
        for indice, (clave, etiqueta) in enumerate(nombres):
            columna = ttk.Frame(marco)
            columna.grid(row=0, column=indice, padx=12, pady=6, sticky="w")
            ttk.Label(columna, text=etiqueta, font=("Segoe UI", 9)).pack()
            variable = tk.StringVar(value="—")
            self.variables_kpi[clave] = variable
            ttk.Label(columna, textvariable=variable, font=("Segoe UI", 14, "bold")).pack()

        marco_texto = ttk.LabelFrame(self.pestana_resumen, text="Informe ejecutivo", padding=10)
        marco_texto.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.texto_resumen = tk.Text(marco_texto, wrap=tk.WORD, font=("Consolas", 10))
        barra = ttk.Scrollbar(marco_texto, orient=tk.VERTICAL, command=self.texto_resumen.yview)
        self.texto_resumen.configure(yscrollcommand=barra.set)
        barra.pack(side=tk.RIGHT, fill=tk.Y)
        self.texto_resumen.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _construir_tablas(self) -> None:
        barra = ttk.Frame(self.pestana_tablas)
        barra.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(barra, text="Ver tabla:").pack(side=tk.LEFT, padx=(0, 6))
        self.combo_tabla = ttk.Combobox(
            barra,
            values=[
                "Dataset enriquecido",
                "Gasto por categoría",
                "Resumen por carrera",
                "Resumen por año",
                "Resumen por método de pago",
                "Perfiles de riesgo",
            ],
            state="readonly",
            width=28,
        )
        self.combo_tabla.current(0)
        self.combo_tabla.pack(side=tk.LEFT)
        self.combo_tabla.bind("<<ComboboxSelected>>", lambda _: self.actualizar_tabla())
        ttk.Button(barra, text="Actualizar tabla", command=self.actualizar_tabla).pack(side=tk.LEFT, padx=6)
        ttk.Button(barra, text="Exportar reportes", command=self.exportar_reportes).pack(side=tk.LEFT)

        marco = ttk.Frame(self.pestana_tablas)
        marco.pack(fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(marco, show="headings", height=20)
        scroll_y = ttk.Scrollbar(marco, orient=tk.VERTICAL, command=self.tree.yview)
        scroll_x = ttk.Scrollbar(marco, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

    def _construir_diagnostico(self) -> None:
        barra = ttk.Frame(self.pestana_diagnostico)
        barra.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(barra, text="ID del estudiante:").pack(side=tk.LEFT, padx=(0, 6))
        self.entrada_id = ttk.Entry(barra, width=10)
        self.entrada_id.insert(0, "1")
        self.entrada_id.pack(side=tk.LEFT)
        ttk.Button(barra, text="Diagnosticar", command=self.diagnosticar).pack(side=tk.LEFT, padx=6)
        ttk.Button(barra, text="Analítica inteligente", command=self.diagnosticar).pack(side=tk.LEFT)

        marco = ttk.LabelFrame(self.pestana_diagnostico, text="Resultado", padding=10)
        marco.pack(fill=tk.BOTH, expand=True)
        self.texto_diagnostico = tk.Text(marco, wrap=tk.WORD, font=("Consolas", 10))
        scroll = ttk.Scrollbar(marco, orient=tk.VERTICAL, command=self.texto_diagnostico.yview)
        self.texto_diagnostico.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.texto_diagnostico.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _construir_graficos(self) -> None:
        barra = ttk.Frame(self.pestana_graficos)
        barra.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(barra, text="Generar / actualizar gráficos", command=self.actualizar_graficos).pack(side=tk.LEFT)
        ttk.Label(barra, text="(se guardan en output/graficos/)").pack(side=tk.LEFT, padx=8)
        self.marco_graficos = ttk.Frame(self.pestana_graficos)
        self.marco_graficos.pack(fill=tk.BOTH, expand=True)
        self.etiqueta_graficos = ttk.Label(
            self.marco_graficos, text="Presione 'Generar / actualizar gráficos' para ver las visualizaciones."
        )
        self.etiqueta_graficos.pack(pady=40)

    def _construir_simulador(self) -> None:
        barra = ttk.LabelFrame(self.pestana_simulador, text="Parámetros de simulación", padding=10)
        barra.pack(fill=tk.X)
        campos = [
            ("cuota", "Aporte mensual (USD)", "150"),
            ("meses", "Meses", "12"),
            ("tasa", "Tasa anual (%)", "5"),
        ]
        self.entradas_sim: dict[str, ttk.Entry] = {}
        for indice, (clave, etiqueta, valor) in enumerate(campos):
            ttk.Label(barra, text=etiqueta).grid(row=0, column=indice * 2, padx=(6, 2), pady=6)
            entrada = ttk.Entry(barra, width=12)
            entrada.insert(0, valor)
            entrada.grid(row=0, column=indice * 2 + 1, padx=(2, 10), pady=6)
            self.entradas_sim[clave] = entrada
        ttk.Button(barra, text="Simular", command=self.simular).grid(row=0, column=6, padx=10)

        self.marco_simulador = ttk.Frame(self.pestana_simulador)
        self.marco_simulador.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.texto_simulacion = tk.Text(self.marco_simulador, height=10, wrap=tk.WORD, font=("Consolas", 10))
        self.texto_simulacion.pack(fill=tk.X)
        self.canvas_frame = ttk.Frame(self.marco_simulador)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------ utilidades
    def cargar_datos(self, ruta: Path, generar_si_falta: bool = False) -> None:
        """Carga el dataset y refresca todas las pestañas."""
        try:
            if generar_si_falta and not ruta.exists():
                generar_dataset_ejemplo(ruta, cantidad=120, semilla=42)
            self.datos = inicializar_datos(ruta)
            self.ruta_csv = ruta
            self.etiqueta_estado.config(text=f"{ruta.name} · {self.datos[1].total()} registros")
            self.actualizar_resumen()
            self.actualizar_tabla()
            self.actualizar_graficos()
        except Exception as exc:  # noqa: BLE001 - interfaz debe mostrar cualquier error
            messagebox.showerror("Error al cargar datos", str(exc))

    def seleccionar_csv(self) -> None:
        ruta = filedialog.askopenfilename(
            title="Seleccionar dataset CSV", filetypes=[("Archivos CSV", "*.csv"), ("Todos", "*.*")]
        )
        if ruta:
            self.cargar_datos(Path(ruta))

    def generar_ejemplo(self) -> None:
        ruta = filedialog.asksaveasfilename(
            title="Guardar dataset sintético", defaultextension=".csv", filetypes=[("Archivos CSV", "*.csv")]
        )
        if ruta:
            self.cargar_datos(Path(ruta), generar_si_falta=True)

    def mostrar_acerca(self) -> None:
        messagebox.showinfo(
            "Acerca de",
            "Analizador de Gastos Estudiantiles y Ahorro\n"
            "Proyecto final — Python multiparadigma, Pandas, NumPy, Matplotlib, Tkinter y Streamlit.",
        )

    @property
    def df(self):
        return self.datos[0]

    @property
    def portafolio(self):
        return self.datos[1]

    @property
    def motor(self):
        return self.datos[3]

    @property
    def informe(self):
        return self.datos[5]

    # -------------------------------------------------------------- resumen
    def actualizar_resumen(self) -> None:
        metricas = calcular_metricas_numpy(self.df)
        resumen_func = calcular_resumen_reduce(self.portafolio.estudiantes)
        self.variables_kpi["estudiantes"].set(str(metricas["n"]))
        self.variables_kpi["ingreso"].set(f"${metricas['ingreso_media']:.2f}")
        self.variables_kpi["ahorro"].set(f"${metricas['ahorro_media']:.2f}")
        self.variables_kpi["deficit"].set(f"{metricas['pct_deficit']:.1f}%")
        self.variables_kpi["riesgo"].set(f"{self.informe.riesgo_promedio:.1f}/100")

        reporte = self.datos[2]
        lineas = [
            "REPORTE EJECUTIVO",
            "=" * 70,
            f"Archivo: {reporte.ruta_archivo}",
            f"Registros válidos: {reporte.registros_validos}",
            f"Nulos corregidos: {reporte.valores_nulos_corregidos}",
            f"Negativos ajustados: {reporte.valores_negativos_corregidos}",
            "",
            f"Ingresos totales: ${resumen_func['ingresos_totales']:.2f}",
            f"Gastos totales: ${resumen_func['gastos_totales']:.2f}",
            f"Ahorro neto global: ${resumen_func['ahorro_neto_total']:.2f}",
            f"Correlación ingreso-ahorro: {metricas['correlacion_ingreso_ahorro']:.3f}",
            "",
            "ANÁLITICA INTELIGENTE",
            "-" * 70,
            f"Distribución de riesgo: {self.informe.distribucion_riesgo}",
            f"Ahorro potencial mensual: ${self.informe.ahorro_potencial_total:.2f}",
        ]
        lineas += [f"- {c}" for c in self.informe.recomendaciones_globales()]
        self.texto_resumen.delete("1.0", tk.END)
        self.texto_resumen.insert(tk.END, "\n".join(lineas))

    # ---------------------------------------------------------------- tablas
    def actualizar_tabla(self) -> None:
        if not self.datos:
            return
        opcion = self.combo_tabla.get()
        if opcion == "Dataset enriquecido":
            df = self.df
        elif opcion == "Gasto por categoría":
            df = tabla_gastos_por_categoria(self.df)
        elif opcion == "Resumen por carrera":
            df = resumen_por_carrera(self.df)
        elif opcion == "Resumen por año":
            df = resumen_por_anio(self.df)
        elif opcion == "Resumen por método de pago":
            df = resumen_por_metodo_pago(self.df)
        elif opcion == "Perfiles de riesgo":
            from src.analisis.recomendador_inteligente import perfiles_a_dataframe
            df = perfiles_a_dataframe(self.informe.perfiles)
        else:
            df = self.df

        self.tree.delete(*self.tree.get_children())
        columnas = [str(c) for c in df.columns]
        self.tree["columns"] = columnas
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130, anchor=tk.W, stretch=True)
        for fila in df.head(500).itertuples(index=False, name=None):
            self.tree.insert(
                "",
                tk.END,
                values=[f"{v:.2f}" if isinstance(v, float) else str(v) for v in fila],
            )

    def exportar_reportes(self) -> None:
        from src.visualizacion.tablas_consola import exportar_reportes

        rutas = exportar_reportes(
            self.df,
            resumen_por_carrera(self.df),
            tabla_gastos_por_categoria(self.df),
            self.datos[4],
            calcular_metricas_numpy(self.df),
            calcular_resumen_reduce(self.portafolio.estudiantes),
            informe_riesgo=self.informe,
        )
        messagebox.showinfo("Reportes exportados", "\n".join(str(r) for r in rutas))

    # ----------------------------------------------------------- diagnóstico
    def diagnosticar(self) -> None:
        if not self.datos:
            return
        texto = self.entrada_id.get().strip()
        if not texto.isdigit():
            messagebox.showwarning("ID inválido", "Ingrese un número entero de estudiante.")
            return
        est = self.portafolio.buscar_por_id(int(texto))
        if est is None:
            messagebox.showwarning("No encontrado", "No existe un estudiante con ese ID.")
            return

        diagnostico = self.motor.diagnosticar(est)
        perfil = evaluar_estudiante(est, self.df)
        lineas = [
            formatear_diagnostico(est, diagnostico),
            "",
            "ANÁLITICA INTELIGENTE",
            "-" * 70,
            perfil.resumen(),
            f"Factores de riesgo: {perfil.factores}",
            f"Meta de ahorro: ${perfil.meta_ahorro_mensual:.2f}/mes",
            f"Fondo de emergencia: ${perfil.fondo_emergencia_objetivo:.2f} en {perfil.meses_para_fondo} meses",
            "",
            "PLAN DE ACCIÓN:",
        ]
        for accion in perfil.plan_accion:
            lineas.append(
                f"  [{accion.orden}] {accion.codigo} {accion.titulo} | "
                f"${accion.impacto_usd_mensual:.2f}/mes | Esfuerzo {accion.esfuerzo}"
            )
            lineas.append(f"      {accion.descripcion}")
        if perfil.anomalias:
            lineas.append("")
            lineas.append("ANOMALÍAS DETECTADAS:")
            for a in perfil.anomalias:
                lineas.append(
                    f"  - {a.categoria_legible}: ${a.monto:.2f} vs ${a.esperado:.2f} ({a.tipo})"
                )
        self.texto_diagnostico.delete("1.0", tk.END)
        self.texto_diagnostico.insert(tk.END, "\n".join(lineas))

    # -------------------------------------------------------------- gráficos
    def actualizar_graficos(self) -> None:
        if not self.datos:
            return
        from src.analisis.procesador_pd import tabla_gastos_por_categoria

        rutas = generar_todos_los_graficos(
            self.df,
            tabla_gastos_por_categoria(self.df),
            resumen_por_carrera(self.df),
        )
        for widget in list(self.marco_graficos.winfo_children()):
            widget.destroy()
        self._imagenes.clear()
        if not rutas:
            ttk.Label(self.marco_graficos, text="No hay datos para generar gráficos.").pack(pady=40)
            return
        lienzo = tk.Canvas(self.marco_graficos)
        barra = ttk.Scrollbar(self.marco_graficos, orient=tk.VERTICAL, command=lienzo.yview)
        lienzo.configure(yscrollcommand=barra.set)
        barra.pack(side=tk.RIGHT, fill=tk.Y)
        lienzo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        marco_interno = ttk.Frame(lienzo)
        lienzo.create_window((0, 0), window=marco_interno, anchor="nw")
        for ruta in rutas:
            imagen = Image.open(ruta)
            if imagen.width > 900:
                alto = int(imagen.height * 900 / imagen.width)
                imagen = imagen.resize((900, alto))
            foto = ImageTk.PhotoImage(imagen)
            self._imagenes[str(ruta)] = foto
            ttk.Label(marco_interno, text=ruta.name, font=("Segoe UI", 9, "bold")).pack(pady=(8, 2))
            ttk.Label(marco_interno, image=foto).pack()
        marco_interno.update_idletasks()
        lienzo.configure(scrollregion=lienzo.bbox("all"))

    # ------------------------------------------------------------ simulador
    def simular(self) -> None:
        try:
            cuota = float(self.entradas_sim["cuota"].get())
            meses = int(self.entradas_sim["meses"].get())
            tasa = float(self.entradas_sim["tasa"].get()) / 100.0
        except ValueError:
            messagebox.showwarning("Entrada inválida", "Revise los valores numéricos del simulador.")
            return
        if cuota <= 0 or meses <= 0:
            messagebox.showwarning("Entrada inválida", "El aporte y los meses deben ser mayores a cero.")
            return

        proy = proyectar_ahorro_compuesto(cuota, meses=meses, tasa_anual=tasa)
        self.texto_simulacion.delete("1.0", tk.END)
        self.texto_simulacion.insert(
            tk.END,
            f"Aporte mensual: ${cuota:.2f} | Meses: {meses} | Tasa anual: {tasa * 100:.2f}%\n"
            f"Acumulado sin interés: ${proy['sin_interes'][-1]:.2f}\n"
            f"Acumulado con interés: ${proy['con_interes'][-1]:.2f}\n"
            f"Ganancia por intereses: ${proy['ganancia_intereses']:.2f}\n\n"
            "Evolución mensual:\n"
            + "\n".join(
                f"  Mes {m:2d}: ${s:.2f} | ${c:.2f}"
                for m, s, c in zip(proy["meses"], proy["sin_interes"], proy["con_interes"])
            ),
        )

        for widget in list(self.canvas_frame.winfo_children()):
            widget.destroy()
        figura = Figure(figsize=(7, 3.2), dpi=100)
        ejes = figura.add_subplot(111)
        ejes.plot(proy["meses"], proy["sin_interes"], "--", label="Sin interés")
        ejes.plot(proy["meses"], proy["con_interes"], label="Con interés")
        ejes.set_xlabel("Mes")
        ejes.set_ylabel("Acumulado (USD)")
        ejes.legend()
        ejes.grid(alpha=0.3)
        figura.tight_layout()
        lienzo = FigureCanvasTkAgg(figura, master=self.canvas_frame)
        lienzo.draw()
        lienzo.get_tk_widget().pack(fill=tk.BOTH, expand=True)


def main() -> None:
    """Inicializa logging y lanza la ventana de Tkinter."""
    configurar_logging()
    root = tk.Tk()
    AplicacionTk(root)
    root.mainloop()


if __name__ == "__main__":
    main()
