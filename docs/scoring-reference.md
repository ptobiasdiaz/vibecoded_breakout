# Referencia de puntuación

```python
from vibecoded_breakout.scoring import calculate_points

# Firma pública
# calculate_points(base_points: int, streak_length: int) -> int
```

- `base_points` es la puntuación base de la jugada.
- `streak_length` es el número de jugadas de la racha.

Ambas entradas admiten enteros no negativos, incluido cero. La función devuelve
el total de puntos de la jugada como entero, calculado con
`base_points + streak_length // 3`. Las rachas de 0 a 2 jugadas no dan
bonificación. Se suma un punto por cada grupo completo de tres jugadas, sin
tope máximo de bonificación.

| Llamada | Resultado |
| --- | ---: |
| `calculate_points(0, 0)` | 0 |
| `calculate_points(10, 0)` | 10 |
| `calculate_points(10, 2)` | 10 |
| `calculate_points(10, 3)` | 11 |
| `calculate_points(10, 4)` | 11 |
| `calculate_points(10, 5)` | 11 |
| `calculate_points(10, 6)` | 12 |
| `calculate_points(10, 3000)` | 1010 |

`calculate_points(-1, 3)` lanza `ValueError` con el mensaje
`base_points must be non-negative`. `calculate_points(10, -1)` lanza
`ValueError` con el mensaje `streak_length must be non-negative`. Si ambos
argumentos son negativos, se detecta primero el error de `base_points`.

Las anotaciones indican el tipo esperado. La implementación solo valida el
signo de las entradas. Fuera del contrato de enteros, por ejemplo,
`calculate_points(10, 3.0)` devuelve `11.0` y `calculate_points(10, "3")`
lanza `TypeError`.

## Verificación

Desde la raíz del repositorio se ejecutaron las cinco pruebas existentes de
puntuación y todas pasaron (`OK`).

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -p test_scoring.py -v
```

También se comprobaron directamente los ejemplos y los casos límite de esta
referencia con la API pública.
