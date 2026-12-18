# SH2 FrameLab

[Español](#español) · [English](#english)

## Español

Mod experimental de rendimiento para **Silent Hill 2 Remake** · v0.2.0 · Unreal Engine 5.1.1 · Steam build 17080069

En una vista fija de la prisión, activar la caché de sombras elevó el promedio de **40,29 a 59,97 FPS** con límite de 60. Al desactivarla, los FPS volvieron a caer. Se repitió dos veces sin cambiar el nivel de calidad de las sombras.

![Cinco bloques consecutivos sin y con caché. Los FPS alternaron entre 40 y 60.](benchmarks/fps.svg)

**Alcance de la prueba.** Se midió el ajuste de sombras con los parches previos activos. El cambio de activación automática y avisos de la v0.2.0 todavía requiere verificación en partida. El resultado corresponde a esa cámara. No hay una cifra para el juego completo ni una comparación contra el juego de fábrica.

## Instalación

1. Cerrá el juego. UE4SS debe estar instalado y admitir scripts Lua. Este mod usa las funciones de UE4SS para registrar atajos y ejecutar acciones en el hilo del juego.
2. Si tenías una versión anterior de este mod, desactivala para no duplicar controles.
3. Descargá **SH2FrameLab-mod.zip** y extraelo directamente en `SHProto/Binaries/Win64/ue4ss/Mods/`. Listo: el ZIP ya contiene la carpeta `SH2FrameLab` con `enabled.txt` y el script. No hace falta instalar dependencias adicionales para el mod. Si instalás desde el código fuente, copiá la carpeta `SH2FrameLab` a `Mods`.

```text
ue4ss/Mods/SH2FrameLab/
├── enabled.txt
└── Scripts/
    └── main.lua
```

4. Cargá una partida. La caché intenta activarse automáticamente 18 segundos después de cargarla. Buscá el aviso de texto `SH2FrameLab: Caché de sombras activada` en el HUD y en el registro de UE4SS. **Pulsá Ctrl + Shift + F11** para apagarla o volver a activarla.

| Control | Estado inicial | Efecto |
|---|---|---|
| Caché de sombras | Activa tras cargar partida, si es compatible | Permanece activa al reiniciar el controlador. Ctrl + Shift + F11 la alterna manualmente. |
| Ctrl + F8 | Activo si se pudo registrar el evento | Alterna el procesamiento temporal de componentes. Al apagarlo, finaliza el aumento en curso. |

Cada cambio manual muestra un aviso de texto en el HUD durante unos segundos y escribe el estado en el registro de UE4SS.

### Sombras

El mod pide al motor que reutilice trabajo de sombras mediante `r.Shadow.CacheWholeSceneShadows`. 18 segundos después de cargar una partida, intenta pasar de 0 a 1 con un controlador válido, `r.Shadow.Virtual.Enable=0` y `r.ShadowQuality>0`. No revierte el ajuste al reiniciar el controlador. Si la caché ya estaba activa por otro ajuste, la respeta y lo indica en el aviso.

**Controlá la imagen al moverte.** Probá puertas, linterna, enemigos y cambios de habitación. Si aparecen sombras congeladas, ausentes o incorrectas, apagá la caché con Ctrl + Shift + F11 y reiniciá el juego si persisten. La prueba fija no cubre estos casos.

### Cargas de nivel

Tras 18 segundos desde el reinicio del controlador, cada carga detectada abre una ventana de cuatro segundos. Si el valor inicial es 25, el mod sube temporalmente `r.Streaming.NumStaticComponentsProcessedPerFrame` a 50. Otra carga extiende la ventana. Al terminar, restaura 25 si el valor sigue en 50. Puede aumentar el trabajo de un cuadro. El beneficio aislado sigue sin cuantificar. Ctrl + F8 desactiva esta función; un aviso confirma el cambio. Esta ventana corta es independiente de la caché de sombras.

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

## English

Experimental performance mod for **Silent Hill 2 Remake** · v0.2.0 · Unreal Engine 5.1.1 · Steam build 17080069

In a fixed Prison view, enabling shadow caching raised the average from **40.29 to 59.97 FPS** with a 60 FPS cap. Disabling it brought performance back down. The result repeated twice without changing shadow quality.

![Five consecutive blocks with and without shadow caching. FPS alternated between 40 and 60.](benchmarks/fps.svg)

**Test scope.** Shadow caching was measured while earlier performance tweaks were active. The v0.2.0 auto-enable and notice changes still need in-game verification. This result applies to the tested camera. It is not a whole-game result or a comparison with an unmodified game.

## Installation

1. Close the game. UE4SS must be installed and support Lua scripts. This mod uses UE4SS functions to register hotkeys and run actions on the game thread.
2. If you have an older version of this mod installed, disable it to avoid duplicate controls.
3. Download **SH2FrameLab-mod.zip** and extract it directly into `SHProto/Binaries/Win64/ue4ss/Mods/`. That is all. The ZIP already contains the `SH2FrameLab` folder with `enabled.txt` and the script. No additional dependencies are needed for the mod. If installing from source, copy the `SH2FrameLab` folder into `Mods`.

```text
ue4ss/Mods/SH2FrameLab/
├── enabled.txt
└── Scripts/
    └── main.lua
```

4. Load a save. The cache attempts to enable automatically 18 seconds after loading. Look for the Spanish text notice in the HUD and UE4SS log. Press **Ctrl + Shift + F11** to turn it off or back on.

| Control | Initial state | Effect |
|---|---|---|
| Shadow cache | Enabled after loading a save when compatible | Stays enabled when the player controller restarts. Ctrl + Shift + F11 toggles it manually. |
| Ctrl + F8 | Enabled if the hook registered | Toggles temporary component processing during level loads. Turning it off ends an active boost. |

Each manual change displays a text notice in the HUD for a few seconds and writes the state to the UE4SS log.

### Shadows

The mod asks the engine to reuse shadow work through `r.Shadow.CacheWholeSceneShadows`. Eighteen seconds after loading a save, it attempts to change 0 to 1 with a valid controller, `r.Shadow.Virtual.Enable=0`, and `r.ShadowQuality>0`. It no longer reverts the setting when the controller restarts. If another tweak already enabled the cache, it preserves that value and says so in the notice.

**Check the image while moving.** Test doors, the flashlight, enemies, and room changes. If shadows appear frozen, missing, or incorrect, turn the cache off with Ctrl + Shift + F11 and restart the game if the issue persists. The fixed-view test does not cover these cases.

### Level loading

Eighteen seconds after the controller restarts, each detected level load opens a four-second window. If the initial value is 25, the mod temporarily raises `r.Streaming.NumStaticComponentsProcessedPerFrame` to 50. Another load extends the window. At the end, it restores 25 if the value is still 50. This can increase work in an individual frame. Its benefit has not been measured in isolation. Ctrl + F8 disables this feature and a notice confirms the change. This short window is independent of shadow caching.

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
