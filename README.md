# SH2 FrameLab

[Español](#español) · [English](#english)

## Español

Mod experimental de rendimiento para Silent Hill 2 Remake · v0.3.3 · Unreal Engine 5.1.1 · Steam build 17080069.

En una vista fija de la prisión, activar la caché de sombras elevó el promedio de 40,29 a 59,97 FPS con límite de 60. Al desactivarla, los FPS volvieron a caer. Se repitió dos veces sin cambiar la calidad de sombras.

![Cinco bloques consecutivos sin y con caché. Los FPS alternaron entre 40 y 60.](benchmarks/fps.svg)

**Alcance:** el resultado corresponde a esa cámara y se midió con parches anteriores activos. El menú y las opciones persistentes de v0.3.3 todavía requieren verificación en partida. No hay una cifra para el juego completo.

## Instalación

1. Cerrá el juego. Hace falta UE4SS con soporte para Lua.
2. Extraé SH2FrameLab-mod.zip directamente en SHProto/Binaries/Win64/ue4ss/Mods/. El ZIP incluye el mod y ModMenu 1.4.0, sin dependencias adicionales.
3. Iniciá el juego y cargá una partida. F7 abre o cierra el menú. Con el cursor del juego visible podés usar las casillas. Cerrá el panel con F7 antes de reanudar. Los cambios se guardan en ue4ss/Mods/SH2FrameLab/config.json y se aplican en cuanto el motor responde al cargar una partida. **F7** solo está disponible en partida con el personaje cargado. Usa el cursor del juego.

**Atajos sin pausar** — Ctrl + Shift + F11 alterna la caché y Ctrl + F8 alterna las cargas. Ambos guardan tu elección sin abrir el panel.

Opción Caché de sombras: controla r.Shadow.CacheWholeSceneShadows. Requiere r.Shadow.Virtual.Enable=0 y r.ShadowQuality>0. Permanece activa hasta desmarcarla.

Opción Procesamiento de cargas 25 a 50: cambia r.Streaming.NumStaticComponentsProcessedPerFrame de 25 a 50 y lo mantiene hasta desmarcarlo. Solo cambia el valor si está en 25. El beneficio de dejarlo activo sigue sin medirse de forma aislada.

Los avisos aparecen como texto en el HUD y en el registro de UE4SS. Si otro ajuste ya controla una variable, FrameLab respeta ese valor.

El menú incluye ModMenu v1.4.0 con cambios locales de foco y entrada, licencia MIT de mattdavida, y su licencia en shared/ModMenu/LICENSE.txt.

Los shaders son opcionales. Consultá docs/shaders.md para el generador.

Para desinstalar, cerrá el juego y quitá SH2FrameLab y shared/ModMenu de ue4ss/Mods. El mod no toca partidas ni perfiles de MangoHud.

## Datos y desarrollo

- [Mediciones y metodología](docs/mediciones.md)
- [Adaptar a otro juego UE5](docs/ue5.md)
- [Cuadros](benchmarks/frames.csv) · [Bloques](benchmarks/blocks.csv) · [Shaders](benchmarks/shaders.csv)

Regenerá los ZIP desde la raíz con python3 tools/package.py. python3 tools/verify.py valida las mediciones y el gráfico.

---

## English

Experimental performance mod for Silent Hill 2 Remake · v0.3.3 · Unreal Engine 5.1.1 · Steam build 17080069.

In a fixed Prison view, enabling shadow caching raised the average from 40.29 to 59.97 FPS with a 60 FPS cap. Disabling it brought performance back down. The result repeated twice without changing shadow quality.

![Five consecutive blocks with and without caching. FPS alternated between 40 and 60.](benchmarks/fps.svg)

**Scope:** the result applies to that camera and was measured with earlier tweaks active. The v0.3.3 menu and persistent options still need in-game verification. There is no whole-game result.

## Installation

1. Close the game. UE4SS with Lua support is required.
2. Extract SH2FrameLab-mod.zip directly into SHProto/Binaries/Win64/ue4ss/Mods/. The ZIP includes the mod and ModMenu 1.4.0, with no separate dependencies.
3. Start the game and load a save. Press F7 to open or close the menu. Use the checkboxes when the game cursor is visible. Close the panel with F7 before resuming. Changes are saved to ue4ss/Mods/SH2FrameLab/config.json and applied as soon as the engine responds when loading a save. **F7** is available only in gameplay with a loaded pawn. It uses the game cursor.

**Shortcuts without pausing** — Ctrl + Shift + F11 toggles shadow caching and Ctrl + F8 toggles streaming. Both save your choice without opening the panel.

Shadow cache controls r.Shadow.CacheWholeSceneShadows. It requires r.Shadow.Virtual.Enable=0 and r.ShadowQuality>0. It stays enabled until unchecked.

Level load processing 25 to 50 changes r.Streaming.NumStaticComponentsProcessedPerFrame from 25 to 50 and keeps it there until unchecked. It only changes the value when it is 25. Its benefit while left on has not been measured in isolation.

Status notices appear as text in the HUD and UE4SS log. If another tweak already controls a variable, FrameLab preserves that value.

The menu bundles ModMenu v1.4.0 with local input and focus changes, MIT licensed by mattdavida. Its license is included at shared/ModMenu/LICENSE.txt.

Shaders are optional. See docs/shaders.md for the generator.

To uninstall, close the game and remove SH2FrameLab and shared/ModMenu from ue4ss/Mods. The mod does not touch saves or MangoHud profiles.

## Data and development

- [Measurements and method](docs/mediciones.md)
- [Adapting to another UE5 game](docs/ue5.md)
- [Frame times](benchmarks/frames.csv) · [Blocks](benchmarks/blocks.csv) · [Shaders](benchmarks/shaders.csv)

Regenerate ZIPs from the root with python3 tools/package.py. python3 tools/verify.py validates the measurements and chart.
