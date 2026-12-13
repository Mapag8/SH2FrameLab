# Adaptación a otros juegos UE5

Se puede reutilizar la metodología de medición y parte del código Lua. Esta versión está diseñada para Silent Hill 2. No se verificó en otros títulos.

| Parte | Qué validar en otro juego |
|---|---|
| Controlador | Sustituir la comprobación de SHPlayerControllerPlay y verificar cuándo ocurre ClientRestart. Comprobar la compatibilidad de UE4SS y UEHelpers. |
| Sombras | Confirmar que la variable existe, se puede escribir y afecta a la ruta de sombras activa. Con sombras virtuales activas, omitir este experimento. Probar luces y objetos en movimiento. |
| Cargas | Localizar el evento de carga real del título. La ruta LevelStreaming.StreamableLevelState:HandleLevelLoaded pertenece a esta integración. Medir el valor inicial y el trabajo por cuadro. Los valores 25, 50, 18 s y 4 s son específicos del ensayo. |
| Shaders | Requiere un generador validado para el formato, versión, biblioteca y distribución de ese título. Nunca copiar los paquetes de SH2 a otro juego ni omitir las comprobaciones de integridad. |

Para un primer port, elegí un juego que admita mods y empezá solo por la prueba de sombras. Registrá el valor inicial, alterná una variable por vez y restaurá el original. Contrastá una vista fija con un recorrido repetible. Si se pierde calidad visual o empeoran los tiempos de cuadro, descartá el ajuste. Medí el procesamiento de componentes por separado antes de incorporarlo.
