# Vibecoded Breakout

Escena interactiva con pygame-ce. Mueve la pala con las flechas izquierda y derecha.
Pulsa Esc o cierra la ventana para salir.

## Instalación

Se requiere Python 3.11 o posterior. Desde la raíz del repositorio, en una
terminal POSIX, ejecuta lo siguiente.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

En PowerShell, activa el entorno con `.venv\Scripts\Activate.ps1`.
pip instala pygame-ce automáticamente.

## Ejecución

Con el entorno activo, puedes usar cualquiera de estos comandos desde cualquier directorio.

```sh
vibecoded-breakout
python -m vibecoded_breakout
```

Para ejecutar tres fotogramas sin pantalla en GNU/Linux, usa

```sh
SDL_VIDEODRIVER=dummy vibecoded-breakout --frames 3
```

## Pruebas y distribuciones

Desde la raíz, después de instalar el paquete, ejecuta lo siguiente.

```sh
python -m unittest discover -s tests
python -m pip install build
python -m build
```

El directorio `dist/` contendrá la distribución fuente y el wheel.
Los archivos de `src/vibecoded_breakout/resources/` se incluyen en ambos formatos.

Para instalar una distribución en otro entorno activo, elige uno de estos
comandos desde la raíz (ajusta la versión al nombre generado).

```sh
python -m pip install dist/vibecoded_breakout-0.1.0-py3-none-any.whl
python -m pip install dist/vibecoded_breakout-0.1.0.tar.gz
```

## Validación de instalación en GNU/Linux

Con Python 3.11 o posterior, `venv` y `ensurepip`, instala tox una vez en
tu entorno de desarrollo con `python -m pip install "tox>=4,<5"`. Desde la
raíz del repositorio, ejecuta la validación completa con un solo comando.

```sh
tox
```

GitHub Actions ejecuta el mismo comando en Ubuntu con Python 3.11 en cada
push y pull request. Tox conserva su entorno en `.tox/` y delega las
instalaciones en `tools/validate_install.py`. También puedes ejecutar la
prueba directamente con `python3 tools/validate_install.py`.

Se necesita acceso a PyPI o un directorio con las dependencias de construcción
y ejecución compatibles (setuptools >= 77 y pygame-ce >= 2.5). Para trabajar
sin red, exporta `PIP_NO_INDEX=1` y `PIP_FIND_LINKS=/ruta/absoluta/a/wheels`.

La herramienta copia los archivos de empaquetado y `src/` a un directorio
temporal en `/tmp`. Construye ambas distribuciones con setuptools en un entorno
propio y crea otros tres entornos independientes para `pip install .`, el
wheel y la distribución fuente. Desde un directorio vacío, ejecuta las dos
formas de arranque durante tres fotogramas con el controlador SDL `dummy`.
También compara los píxeles de la escena con el fondo y la pala del SVG centrada.

Cada arranque y la comprobación gráfica disponen de 10 segundos por separado.
El límite global es de cinco minutos. Un fallo detiene la prueba con código
distinto de cero. Al terminar, incluso por error, se eliminan la copia, las
distribuciones, la caché temporal y los entornos. Usa `python -m build` si
quieres conservar las distribuciones.

## Estructura y desarrollo

Para trabajar sobre el código, ejecuta `python -m pip install -e .` dentro
del entorno de desarrollo. Las pruebas de `tests/` cubren el núcleo, los
adaptadores de pygame-ce y los puntos de entrada del paquete instalado.

En `src/vibecoded_breakout/`, `__init__.py` define la función `main` que
usan el comando de consola y `__main__.py`. El núcleo se reparte entre
`actions.py` (acciones), `state.py` (estado inmutable), `update.py` (reglas
y tiempo transcurrido en segundos) y `loop.py` (bucle y cierre de adaptadores).
`ports.py` define los protocolos y `frontend.py` los implementa con pygame-ce.

### Incorporar recursos

Guarda los nuevos archivos bajo `src/vibecoded_breakout/resources/`.
La regla `resources/**/*` de `pyproject.toml` los incluye como datos del
paquete. Accede a ellos desde el paquete con `importlib.resources`, como en
este ejemplo de lectura binaria.

```python
from importlib.resources import files
import pygame

asset = files("vibecoded_breakout").joinpath("resources", "paddle.svg")
with asset.open("rb") as stream:
    paddle = pygame.image.load(stream, asset.name)
```

Añade una prueba que lea el nuevo recurso desde el paquete instalado y vuelve
a construir las distribuciones. Si cambia la posición inicial de la pala,
actualiza también la comparación gráfica de `tools/validate_install.py`.

### Añadir un frontend

1. Crea un módulo junto a `frontend.py`. Implementa `Input.poll()` para
   devolver un conjunto de acciones por fotograma. Traduce la petición de
   cierre a `Action.QUIT` y respeta el límite opcional de fotogramas.
2. Implementa `Renderer.render(state)` para dibujar el estado recibido.
   Usa `state.paddle_position` como fracción del recorrido disponible.
3. Implementa `close()` en ambos adaptadores y pásalos a
   `loop.run(controls, renderer)`. El bucle llama a ambos cierres incluso
   ante errores. Libera cualquier recurso adquirido si falla la inicialización
   antes de entrar en el bucle.
4. Expón una función `play(frames=None)` y conecta su selección en `main`.
   Prueba la entrada, el dibujo y el cierre siguiendo `tests/test_frontend.py`.
