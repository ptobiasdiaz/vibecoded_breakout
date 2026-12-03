# Vibecoded Breakout

Desde la raíz del proyecto, instala el juego y sus dependencias con pip en un entorno virtual activo.

```bash
python -m pip install .
```

Si tienes un wheel, instálalo con `python -m pip install /ruta/al/vibecoded_breakout-0.1.0-py3-none-any.whl`.

Con el mismo entorno activo, ejecuta el juego desde cualquier directorio.

```bash
vibecoded-breakout
```

La ventana muestra el texto del asset de muestra incluido en el paquete. Ciérrala para salir.

## Funciones puras de puntuación y progresión

Los módulos de puntuación y progresión no importan `pygame` y los ejemplos pueden ejecutarse sin inicializarlo.

Puedes ejecutar los ejemplos desde la raíz del repositorio con `PYTHONPATH=src python3`, sin instalar Pygame.

`calculate_points(base_points, streak_length)` recibe los puntos base y la longitud de la racha, ambos enteros no negativos. Devuelve los puntos base más un punto por cada tres jugadas de la racha.

```python
from vibecoded_breakout.scoring import calculate_points

print(calculate_points(base_points=0, streak_length=3))  # 1
```

`calculate_level(progress, thresholds)` recibe el progreso acumulado y una secuencia de umbrales en orden ascendente, todos enteros no negativos. Devuelve el nivel inicial (1) más uno por cada umbral alcanzado. Un umbral cuenta en cuanto el progreso lo iguala.

```python
from vibecoded_breakout.progression import calculate_level

print(calculate_level(progress=20, thresholds=[10, 20, 30]))  # 3
```
