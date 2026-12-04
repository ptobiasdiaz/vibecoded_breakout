# Referencia de progresión

```python
calculate_level(progress: int, thresholds: Sequence[int]) -> int
```

La función está en `vibecoded_breakout.progression`. `progress` es el progreso acumulado, un entero no negativo. `thresholds` es una secuencia de enteros no negativos ordenada de menor a mayor, como una lista o una tupla.

Devuelve el nivel como entero. Parte de 1 y suma 1 por cada umbral menor o igual que el progreso. Los umbrales repetidos cuentan por separado. Tras alcanzar el último umbral, el nivel se mantiene en `1 + len(thresholds)`.

## Ejemplos comprobados

```python
from vibecoded_breakout.progression import calculate_level

assert calculate_level(9, (10, 20, 30)) == 1
assert calculate_level(10, (10, 20, 30)) == 2
assert calculate_level(11, (10, 20, 30)) == 2
assert calculate_level(20, [10, 20, 30]) == 3
assert calculate_level(30, (10, 20, 30)) == 4
assert calculate_level(35, (10, 20, 30)) == 4
assert calculate_level(35, ()) == 1
assert calculate_level(0, (0, 10)) == 2
assert calculate_level(10, (10, 10, 20)) == 3
```

## Validación de entradas

- Un progreso negativo genera `ValueError`, incluso con una secuencia vacía.
- Un primer umbral negativo genera `ValueError`. En una secuencia ordenada, basta comprobar ese primer elemento para detectar cualquier umbral negativo.
- El orden y los tipos forman parte del contrato de entrada. La función no los comprueba explícitamente.

## Pruebas existentes

Desde la raíz del repositorio, `PYTHONPATH=src python3 -m unittest discover -s tests -p test_progression.py -v` ejecutó 7 pruebas con resultado `OK`.
