# Contratos del juego

El paquete `contracts` requiere Python 3.10 o posterior y solo importa la biblioteca estándar.

## Dependencias

- La aplicación consume los contratos, coordina entradas y simulación y entrega instantáneas y eventos a los adaptadores.
- La simulación consume acciones de juego y definiciones de nivel, y emite eventos de dominio. El módulo de reglas define los tipos concretos de datos de nivel, vista del mundo y detalle de eventos.
- Los adaptadores de entrada, presentación, audio y persistencia implementan los protocolos estructurales de `contracts.ports`. El punto de arranque construye e inyecta las implementaciones. Los contratos y la simulación pueden importarse sin cargar esos adaptadores.
- El adaptador de persistencia lee y analiza el JSON, y llama a `decode_level_catalog` con el decodificador de las reglas. Un repositorio en memoria puede suministrar directamente definiciones tipadas y validadas.

## Catálogo de niveles

```json
{
  "schema_version": 1,
  "levels": [
    {"id": "inicio", "title": "Inicio", "data": {}},
    {"id": "segundo", "title": "Segundo nivel", "data": {}}
  ]
}
```

El ejemplo ilustra la estructura común. Las reglas del juego determinan si un objeto `data` vacío es válido.

- El objeto raíz contiene exactamente `schema_version` y `levels`. El orden del array determina el orden de juego y de selección. Para añadir o reordenar niveles se edita el array.
- Cada nivel contiene exactamente `id`, `title` y `data`. Los identificadores son únicos dentro del catálogo, usan minúsculas ASCII y dígitos, y admiten guiones simples entre grupos. El identificador permanece estable al cambiar el título o la posición. El título contiene al menos un carácter distinto de espacio en blanco.
- `data` es un objeto JSON. El decodificador de las reglas comprueba sus campos y restricciones y devuelve los datos tipados, o lanza `ValueError` con la causa. El repositorio debe completar la validación antes de entregar el catálogo.
- El adaptador detecta errores de lectura y sintaxis JSON. El decodificador del catálogo rechaza estructuras inválidas, catálogos vacíos, identificadores repetidos y datos inválidos con `InvalidLevelCatalog`, que incluye la ruta y el motivo. Una versión entera desconocida produce `UnsupportedLevelVersion`. Un campo de versión ausente o de otro tipo se considera una definición inválida.

## Entrada, pantallas y simulación

| Contrato | Uso |
| --- | --- |
| `InputSource.poll()` | Consume el lote de acciones en orden de llegada. Un lote vacío indica ausencia de entradas pendientes. El adaptador traduce teclas, mandos u otras fuentes al mismo vocabulario lógico. |
| `GlobalAction` y `SelectLevel` | La aplicación procesa salir, abrir el menú, iniciar una partida, abrir puntuaciones u opciones, continuar desde créditos, pausar, reanudar, reiniciar y seleccionar por identificador. La aplicación decide si la acción es válida en la pantalla actual. |
| `GameAction` | Movimiento en cuatro direcciones y acción principal. La aplicación entrega estas acciones a la simulación durante la partida. El adaptador puede emitir acciones repetidas cuando corresponda. |
| `MovePaddle` | Solicita una posición horizontal normalizada en el campo. La simulación decide cómo aplicar la posición a la pala. |
| `EnterInitialsText` e `InitialsAction` | Entregan texto, borrado y confirmación. La aplicación valida y refleja las iniciales en la siguiente instantánea. |
| `Presenter.render()` | Recibe una instantánea completa de créditos, menú, partida, pausa, resultado, puntuaciones, opciones o iniciales. Menú conserva el orden del catálogo. Pausa conserva la última vista y resultado incluye la vista final y el desenlace. El contador de simulación comienza en cero para cada intento. |
| `SimulationEvent` | `LevelStarted` marca el inicio de un intento y `LevelFinished` indica que se completó o falló. `GameplayEvent` transporta un detalle tipado de las reglas. El orden del lote refleja el orden de emisión. |
| `AudioOutput.play()` | Recibe cada lote de eventos recién emitidos una vez. El adaptador decide qué eventos reproducir y qué recursos usar. |

Las instantáneas y los eventos son valores de solo lectura. Los tipos concretos que se inserten en ellos también deben ser inmutables o representar una copia independiente del estado vivo. Las vistas contienen datos de juego y excluyen superficies, sonidos y objetos de entrada de la biblioteca gráfica.

El arranque puede usar una misma instancia de `frontend.PygameFrontend` como
`Presenter` e `InputSource`. El adaptador requiere pygame-ce y recibe una
superficie de destino y una función que proyecta la vista del mundo en
`frontend.GameGeometry`. El arranque debe inicializar el vídeo y puede activar
la repetición de teclas con `pygame.key.set_repeat` para el movimiento continuo.
