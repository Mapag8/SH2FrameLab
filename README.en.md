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
