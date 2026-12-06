# Campaña local

Instala el proyecto con `python -m pip install .` y ejecuta `campana-local`.
Mueve la pala con el ratón o con las flechas izquierda y derecha. Lanza la
bola con espacio o con un clic en el campo. Pulsa P para pausar y ESC para
cerrar la aplicación. En Opciones puedes activar o silenciar la música y los
efectos durante la sesión.

## Niveles

El catálogo UTF-8 `adaptadores/recursos/campana.json` contiene tres mapas originales
en orden de campaña. El objeto raíz tiene `schema_version: 1` y un array `levels`.
Cada entrada contiene `id`, `title` y `data`. Los identificadores son únicos y
estables. Admiten minúsculas ASCII y dígitos, con guiones simples entre grupos.
El título debe contener texto visible.

En los mapas incluidos, `data` tiene un único campo `rows`. Es un array no vacío
de cadenas de la misma longitud. `#` representa un muro, `.` suelo, `S` el inicio
y `E` la salida. Cada mapa tiene exactamente un inicio y una salida.

`PackagedLevelRepository(decode_campaign_map).load_catalog()` valida el catálogo
y devuelve los mapas como valores inmutables. La aplicación puede inyectar el
decodificador de sus reglas. Los errores identifican el recurso empaquetado y,
si corresponde, la ruta JSON del campo inválido.

## Puntuaciones

`JsonScoreRepository()` usa `scores.json` en el directorio de datos del usuario.

| Sistema | Directorio |
| --- | --- |
| Linux y otros Unix | `$XDG_DATA_HOME/campana-local` si la variable contiene una ruta absoluta. En otro caso, `~/.local/share/campana-local`. |
| macOS | `~/Library/Application Support/campana-local` |
| Windows | `%LOCALAPPDATA%/campana-local`, con `~/AppData/Local/campana-local` como alternativa |

El archivo JSON en UTF-8 contiene `schema_version: 1` y un array `scores`.
Cada puntuación tiene `level_id` y `player` como textos y `points` como entero.
`load()` devuelve una tupla en orden de almacenamiento y devuelve una tupla vacía
si el archivo aún no existe. `save(scores)` reemplaza la instantánea completa
tras escribir y sincronizar un archivo temporal en el mismo directorio.
Si coinciden varias escrituras, queda la última instantánea reemplazada con éxito.
La aplicación elige qué puntuaciones guarda y en qué orden. Se puede inyectar una
ruta con `JsonScoreRepository(path)`.

## Audio

`MixerAudioOutput()` usa `pygame.mixer` y sintetiza una melodía en bucle y tonos
originales. `play(events)` inicia la música con `LevelStarted`, la detiene con
`LevelFinished` y reproduce los tonos correspondientes. También ofrece
`start_music()`, `stop_music()` y `set_volume(music=..., effects=...)`, con valores
entre 0 y 1. `close()` libera los sonidos y cierra el mezclador si lo inicializó
el adaptador.

Con `enabled=False` o si falla la inicialización de audio, el adaptador acepta
eventos en silencio. La causa del fallo queda disponible en `initialization_error`.

## Distribución

Construir la distribución fuente y la rueda desde la raíz con
`python -m build`. El comando instalado `campana-local` abre el
juego con el catálogo `adaptadores/recursos/ladrillos.json`. Usa
`python -m adaptadores` para validar y enumerar el catálogo de mapas.
