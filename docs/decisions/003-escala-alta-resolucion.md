# ADR-003 — La app maneja la escala de pantalla de Windows

Estado: aceptado (2026-12-04)

## Contexto
Con la escala de Windows al 150 % (la del equipo de desarrollo: 1920×1080), la app se veía borrosa. `run_app` creaba la ventana con `high_dpi=False`: la app dibujaba a 1280×720 y Windows agrandaba la imagen de la ventana entera, como una foto.

En la spec 001 se había elegido así porque, con `high_dpi=True`, la letra crece con la escala pero las medidas fijas en píxeles no: anchos de columna, alto de fila, tamaño de los diálogos. Con esas medidas sin escalar, las filas de las tablas quedaban apretadas y las columnas y los diálogos, cortos.

## Decisión
- `run_app` (`frontend/main_window.py`) crea la ventana con `high_dpi=True`. La app dibuja en la resolución real de la pantalla y se ve nítida.
- Las medidas en píxeles que le hacen lugar al texto pasan por `escalar(widget, medida)` (`frontend/styles/theme.py`). Esa función usa `scale_size` de ttkbootstrap: da la misma medida con la escala al 100 % y 1,5 veces la medida al 150 %. Son estas:
  - alto de fila de las tablas y relleno de los botones (tema);
  - ancho de las columnas de las cuatro secciones y de los diálogos;
  - tamaño y mínimo de cada diálogo, y mínimo de la ventana principal (1100×640 con la escala al 100 %);
  - medidas de la grilla de horarios de Programar turno.
- Los márgenes entre controles (`padx`, `pady`, `padding` de cada pantalla) no se escalan.

## Alternativas descartadas
- Escalado "GDI" de Windows (`DPI_AWARENESS_CONTEXT_UNAWARE_GDISCALED`): se probó y el texto sale igual de borroso, porque Tk dibuja cada ventana primero en una imagen en memoria.
- Escalar también los márgenes de cada pantalla: son unos 376 números en `frontend/`. El cambio es mucho más grande y nada queda cortado sin él; al 150 % los controles se ven apenas más juntos.

## Consecuencias
- Con la escala al 100 %, `escalar` devuelve la misma medida: en un equipo así la app queda como antes.
- Una medida nueva en píxeles que le hace lugar al texto tiene que pasar por `escalar` (convención en `AGENTS.md`).
- La escala se toma del monitor donde abre la app. Si se mueve la ventana a un monitor con otra escala, no se recalcula.
- Los tests corren con `high_dpi=True` (el valor por defecto de ttkbootstrap), así que los que comparan medidas usan `escalar`.
