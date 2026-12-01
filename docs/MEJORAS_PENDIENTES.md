# Lista de mejoras para FinSight (roadmap)

Estado actual: **login + panel, asistente con voz, 8 pestañas, 34 pruebas**. Marca ✅ lo ya implementado y 🎯 lo recomendable para seguir creciendo.

## ✅ Ya implementado
1. Diseño profesional: hero corporativo, KPI cards, paleta y tipografía consistentes.
2. Login, registro y acceso rápido con contraseñas hasheadas PBKDF2 + salt.
3. Panel conectado con 8 pestañas y filtros dinámicos.
4. Carga de CSV propio desde el sidebar.
5. Evaluador personal en vivo con riesgo y plan de acción.
6. Asistente con voz que responde sobre los datos del panel.
7. Apartado pedagógico "¿Qué significa?".
8. 34 pruebas (modelos, paradigmas, análisis, auth, asistente, interfaces).

## 🎯 Mejoras recomendadas (priorizadas)

### Alta prioridad
1. **Despliegue público**: publicar en Streamlit Community Cloud para obtener un link `https://...streamlit.app` permanente y compartible sin depender de la IP local.
2. **Persistencia del asistente**: guardar el historial de chat por usuario en `data/` o base de datos para retomar conversaciones.
3. **Reconocimiento de voz de entrada**: añadir micrófono (Web Speech API) para preguntar hablando, además de la respuesta en voz.
4. **Control de acceso por rol**: ocultar el evaluador o la carga de CSV para usuarios `Invitado` y auditar acciones de `Administrador`.

### Media prioridad
5. **Base de datos real**: sustituir `data/usuarios.json` por SQLite/PostgreSQL con ORM (SQLAlchemy) y sesiones con expiración.
6. **Recuperación de contraseña**: flujo con correo y token de un solo uso.
7. **Exportar informe en PDF**: botón que genere el resumen ejecutivo + gráficos en PDF para entregar al docente.
8. **Filtros guardados**: permitir guardar combinaciones de filtros por usuario ("Mis vistas").
9. **Más modelos analíticos**: regresión simple para estimar ahorro futuro y clustering de perfiles de gasto (scikit-learn).

### Baja prioridad / pulido
10. **Modo oscuro** con selector en el sidebar.
11. **Internacionalización** completa (inglés/español) con un diccionario de textos.
12. **Notificaciones** cuando un estudiante pase a nivel CRÍTICO.
13. **Accesibilidad**: revisar contraste de colores y navegación por teclado.
14. **CI con GitHub Actions**: ejecutar `pytest` automáticamente en cada push.

## Cómo priorizar para una entrega académica
- Si el objetivo es **mostrar** a amigos/docente: haz primero el despliegue público (1) y ensaya la demo del asistente con voz.
- Si el objetivo es **defender técnicamente**: refuerza (4), (9) y (14); son los que mejor demuestran madurez de ingeniería.
- Si el objetivo es **producción**: empieza por (5), (3) y (6).
