# SH2 FrameLab

Mod experimental de rendimiento para **Silent Hill 2 Remake** · v0.1.0 · Unreal Engine 5.1.1 · Steam build 17080069

En una vista fija de la prisión, activar la caché de sombras elevó el promedio de **40,29 a 59,97 FPS** con límite de 60. Al desactivarla, los FPS volvieron a caer. Se repitió dos veces sin cambiar el nivel de calidad de las sombras.

![Cinco bloques consecutivos sin y con caché. Los FPS alternaron entre 40 y 60.](benchmarks/fps.svg)

**Alcance de la prueba.** Se midió el ajuste de sombras con los parches previos activos. La integración de ambos controles en un único script pasó pruebas simuladas y queda pendiente probarla en partida. El resultado corresponde a esa cámara. No hay una cifra para el juego completo ni una comparación contra el juego de fábrica.

## Instalación

1. Cerrá el juego. Necesitás UE4SS con UEHelpers, soporte de Lua, atajos y ejecución diferida en el hilo de juego. La prueba de los componentes se hizo con Proton y DirectX 12. No se incluyen dependencias.
2. Si tenías instaladas versiones anteriores de las funciones de sombras o cargas de este proyecto, desactivalas y mové sus carpetas fuera de Mods para evitar duplicar controles. Dejá apagadas las sondas de medición. Conservá una copia por si querés volver atrás.
3. Extraé **SH2FrameLab-mod.zip** en `SHProto/Binaries/Win64/ue4ss/Mods/`. Si descargaste el código fuente, copiá solo la carpeta interna `SH2FrameLab` que contiene `enabled.txt`. Comprobá la estructura.

```text
ue4ss/Mods/SH2FrameLab/
├── enabled.txt
└── Scripts/
    └── main.lua
```

4. Cargá una partida. Buscá `[SH2FrameLab] Loaded` en el registro de UE4SS. **Pulsá Ctrl + Shift + F11** en una zona lenta para probar la caché. El registro debe indicar `Shadow cache on`. Si muestra `Shadow settings left unchanged`, revisá las condiciones de abajo.

| Control | Estado inicial | Efecto |
|---|---|---|
| Ctrl + Shift + F11 | Manual | Alterna la caché de sombras. Se libera al reiniciar el controlador de la partida. |
| Ctrl + F8 | Activo si se pudo registrar el evento | Alterna el procesamiento temporal de componentes. Al apagarlo, finaliza el aumento en curso. |

### Sombras

El mod pide al motor que reutilice trabajo de sombras mediante `r.Shadow.CacheWholeSceneShadows`. Solo intenta pasar de 0 a 1 con un controlador de partida válido, `r.Shadow.Virtual.Enable=0` y `r.ShadowQuality>0`. Si la caché ya estaba activa, la deja como estaba.

**Controlá la imagen al moverte.** Probá puertas, linterna, enemigos y cambios de habitación. Si aparecen sombras congeladas, ausentes o incorrectas, repetí el atajo y reiniciá el juego si persisten. La prueba fija no cubre estos casos. Por eso la activación es manual.

### Cargas de nivel

Tras 18 segundos desde el reinicio del controlador, cada carga detectada abre una ventana de cuatro segundos. Si el valor inicial es 25, el mod sube temporalmente `r.Streaming.NumStaticComponentsProcessedPerFrame` a 50. Otra carga extiende la ventana. Al terminar, restaura 25 si el valor sigue en 50. Puede aumentar el trabajo de un cuadro. El beneficio aislado sigue sin cuantificar. Para arrancar sin este ajuste, cambiá `STREAM_ON_START` a `false` en el script.

### Shaders opcionales

El [generador local](docs/shaders.md) prepara datos a partir de una instalación compatible. El mod Lua funciona sin este paso. Si ya tenés instalado un paquete de shaders compatible generado con esta herramienta, conservá una sola copia. El ZIP público excluye los datos generados.

### Desinstalación

Cerrá el juego, retirá la carpeta SH2FrameLab de Mods y, si los instalaste, los tres archivos indicados en la guía de shaders. Reiniciá. El script no escribe en Engine.ini, partidas ni perfiles de MangoHud. El límite de FPS depende de tu configuración. Evitá combinar ajustes que escriban las mismas variables.

## Datos y desarrollo

- [Comparaciones, metodología y límites](docs/mediciones.md)
- [Cómo evaluar otro juego UE5](docs/ue5.md)
- [Cuadros anónimos](benchmarks/frames.csv) · [Bloques](benchmarks/blocks.csv) · [Shaders](benchmarks/shaders.csv)

Desde la raíz, con Python 3.10+ y Lua 5.4, ejecutá lo siguiente.

```sh
python3 tools/verify.py
lua tests/simulate.lua
python3 tools/package.py
```

La primera orden valida FPS, p99 y gráfico. Usá `--chart` para regenerar el SVG. La simulación incluye el rechazo deliberado de un cambio y debe terminar en `OK`. El empaquetador crea ambos ZIP en `dist/` desde una lista explícita de archivos. Publicá solo el código, los datos anónimos y esos ZIP. Revisá la identidad de autor de Git antes de crear commits públicos.

---

# SH2 FrameLab

Experimental performance mod for **Silent Hill 2 Remake** · v0.1.0 · Unreal Engine 5.1.1 · Steam build 17080069

In a fixed Prison view, enabling shadow caching raised the average from **40.29 to 59.97 FPS** with a 60 FPS cap. Disabling it brought performance back down. The result repeated twice without changing shadow quality.

![Five consecutive blocks with and without shadow caching. FPS alternated between 40 and 60.](benchmarks/fps.svg)

**Test scope.** Shadow caching was measured while earlier performance tweaks were active. The integration of both controls into one script passed simulated tests and still needs an in-game test. This result applies to the tested camera. It is not a whole-game result or a comparison with an unmodified game.

## Installation

1. Close the game. UE4SS with UEHelpers, Lua support, key bindings, and delayed game-thread execution is required. The components were tested with Proton and DirectX 12. Dependencies are not included.
2. If you have earlier versions of this project's shadow or level-loading functions installed, disable them and move their folders out of Mods to avoid duplicate controls. Keep measurement probes disabled. Save a backup if you want to revert.
3. Extract **SH2FrameLab-mod.zip** into `SHProto/Binaries/Win64/ue4ss/Mods/`. If you downloaded the source, copy only the inner `SH2FrameLab` folder containing `enabled.txt`. Verify the layout.

```text
ue4ss/Mods/SH2FrameLab/
├── enabled.txt
└── Scripts/
    └── main.lua
```

4. Load a save. Look for `[SH2FrameLab] Loaded` in the UE4SS log. Press **Ctrl + Shift + F11** in a slow area to test shadow caching. The log should show `Shadow cache on`. If it shows `Shadow settings left unchanged`, check the requirements below.

| Control | Initial state | Effect |
|---|---|---|
| Ctrl + Shift + F11 | Manual | Toggles shadow caching. Released when the save's player controller restarts. |
| Ctrl + F8 | Enabled if the hook registered | Toggles temporary component processing during level loads. Turning it off ends an active boost. |

### Shadows

The mod asks the engine to reuse shadow work through `r.Shadow.CacheWholeSceneShadows`. It only attempts to change 0 to 1 with a valid in-game controller, `r.Shadow.Virtual.Enable=0`, and `r.ShadowQuality>0`. If caching is already enabled, it leaves the value unchanged.

**Check the image while moving.** Test doors, the flashlight, enemies, and room changes. If shadows appear frozen, missing, or incorrect, toggle the setting again and restart the game if the issue persists. The fixed-view test does not cover these cases, so activation is manual.

### Level loading

Eighteen seconds after the controller restarts, each detected level load opens a four-second window. If the initial value is 25, the mod temporarily raises `r.Streaming.NumStaticComponentsProcessedPerFrame` to 50. Another load extends the window. At the end, it restores 25 if the value is still 50. This can increase work in an individual frame. Its benefit has not been measured in isolation. To start with this feature off, set `STREAM_ON_START` to `false` in the script.

### Optional shaders

The [local generator](docs/shaders.md) prepares data from a compatible game installation. The Lua mod works without this step. If you already have a compatible shader package generated with this tool, keep only one copy. The public ZIP excludes generated data.

### Uninstall

Close the game, remove the SH2FrameLab folder from Mods and, if installed, the three files listed in the shader guide. Restart the game. The script does not write to Engine.ini, saves, or MangoHud profiles. The FPS cap depends on your own settings. Avoid combining tweaks that write to the same variables.

## Data and development

- [Measurements, method, and limitations](docs/mediciones.md)
- [Adapting to another UE5 game](docs/ue5.md)
- [Anonymous frame times](benchmarks/frames.csv) · [Blocks](benchmarks/blocks.csv) · [Shaders](benchmarks/shaders.csv)

From the repository root, with Python 3.10+ and Lua 5.4, run:

```sh
python3 tools/verify.py
lua tests/simulate.lua
python3 tools/package.py
```

The first command validates FPS, p99, and the chart. Use `--chart` to regenerate the SVG. The simulation deliberately rejects one setting change and should finish with `OK`. The packager creates both ZIPs in `dist/` from an explicit file list. Review Git author identity before creating public commits.
