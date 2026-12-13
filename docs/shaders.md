# Generación opcional de shaders

El generador lee el índice IoStore y los datos del juego. Selecciona grupos comprimidos de al menos 16 entradas y 64 KiB expandidos. Los descomprime localmente, les asigna identificadores nuevos y actualiza las referencias en una copia de las bibliotecas. Verifica los datos reconstruidos contra el contenido de origen. En la versión probada se validaron 1595 grupos únicos y 56 023 entradas. Esto reduce la necesidad de descomprimir esos grupos al usarlos. La compilación de pipelines y el procesamiento de Vulkan son procesos distintos.

## Requisitos

- Linux, Python 3.10 o superior sin optimización, biblioteca del sistema `libblake3.so` y una copia local autorizada y compatible de `liboodle-data-shared.so`. Las bibliotecas se ejecutan en tu equipo. Usá fuentes de confianza.
- Silent Hill 2 de Steam, build 17080069. El script comprueba los SHA-256 del índice y del códec. Si no coinciden, detené la instalación.
- Reservá 1 GiB para generar los archivos y otro para copiarlos. El contenido original se conserva.

## Procedimiento

Cerrá el juego. Desde la raíz del código fuente, definí `GAME` con el directorio del juego y `CODEC` con la ruta a la biblioteca. Ejecutá en una carpeta de trabajo fuera del juego.

```sh
python3 tools/build_shaders.py --paks "$GAME/SHProto/Content/Paks" --codec "$CODEC"
```

La salida se crea en `build/shaders/`. Si ya existe, elegí una carpeta nueva mediante `--output`. Tras la verificación, copiá juntos los tres archivos siguientes a `SHProto/Content/Paks/~mods/`, creando la carpeta si hace falta.

- `ZZ_SH2Shaders_1_P.pak`
- `ZZ_SH2Shaders_1_P.utoc`
- `ZZ_SH2Shaders_1_P.ucas`

Se conserva el nombre de SH2Shaders 0.1 por compatibilidad. Los tres archivos generados se comprobaron por SHA-256 frente a esa versión. Evitá duplicados y paquetes que sustituyan las mismas bibliotecas. No sobrescribas archivos existentes. Si el juego se actualiza, retiralos antes de iniciar y comprobá de nuevo la compatibilidad.

Para desinstalar, cerrá el juego y retirá únicamente el trío instalado. **No subas estos archivos a GitHub.** Contienen datos derivados de tu copia del juego. El generador, los ZIP y las pruebas se mantienen separados de esa salida.
