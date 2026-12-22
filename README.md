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
