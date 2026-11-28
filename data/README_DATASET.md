# Dataset del Proyecto: Student Spending Habits / Personal Finance Data

## Esquema Principal (`student_spending.csv`)
El archivo incluido `data/student_spending.csv` sigue exactamente la estructura del dataset **Student Spending Habits Dataset** de Kaggle:

- `age`: Edad del estudiante (años)
- `gender`: Género (`Male`, `Female`, `Non-binary`)
- `year_in_school`: Año académico (`Freshman`, `Sophomore`, `Junior`, `Senior`)
- `major`: Carrera universitaria (`Computer Science`, `Engineering`, `Psychology`, `Biology`, `Economics`)
- `monthly_income`: Ingreso mensual disponible (USD)
- `financial_aid`: Ayuda financiera / beca prorrateada mensual (USD)
- `tuition`: Matrícula prorrateada o gasto académico (USD)
- `housing`: Alojamiento / renta mensual (USD)
- `food`: Alimentación mensual (USD)
- `transportation`: Transporte mensual (USD)
- `books_supplies`: Libros y útiles (USD)
- `entertainment`: Entretenimiento y ocio (USD)
- `personal_care`: Cuidado personal (USD)
- `technology`: Tecnología y suscripciones (USD)
- `health_wellness`: Salud y bienestar (USD)
- `miscellaneous`: Otros gastos varios (USD)
- `preferred_payment_method`: Método de pago preferido (`Debit Card`, `Credit Card`, `Cash`, `Mobile Payment App`)

## Cómo usar el archivo descargado directamente desde Kaggle
1. Descarga el dataset desde Kaggle (por ejemplo `student_spending.csv` o el CSV de `ramyapintchy/personal-finance-data`).
2. Reemplaza `data/student_spending.csv` o pasa la ruta por parámetro:
   ```bash
   python main.py --archivo data/tu_archivo.csv
   ```
3. El módulo `src/datos/cargador.py` detecta y limpia automáticamente columnas faltantes, valores nulos, tipos numéricos y casos de borde.
