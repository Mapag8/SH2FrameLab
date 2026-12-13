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
