# Qué cambió y cómo se midió

## Bajada sostenida de FPS

Se usó la misma cámara en la prisión, con límite de 60 FPS, Ultra Plus, RT desactivado, SH2Fluidez y SH2Shaders presentes. Sombras de calidad 5, sombras virtuales desactivadas, presupuesto de caché de 150 MB, HZB 0 y Nanite 1. Solo se alternó la caché de sombras. No se registraron eventos de cambio de subnivel ni expulsiones de memoria durante los cinco bloques.

| Bloque | Caché | Cuadros | FPS | p99 ms | CPU del hilo RHI ms/cuadro | GPU % | Pico de VRAM del juego MiB |
|---:|:---:|---:|---:|---:|---:|---:|---:|
| 1 | No | 395 | 40,49 | 30,75 | 21,40 | 94,0 | 5344 |
| 2 | Sí | 585 | 60,00 | 16,71 | 11,51 | 84,8 | 5374 |
| 3 | No | 391 | 40,06 | 32,68 | 21,48 | 93,6 | 5380 |
| 4 | Sí | 585 | 59,95 | 16,89 | 11,75 | 85,7 | 5384 |
| 5 | No | 394 | 40,32 | 31,05 | 21,27 | 93,1 | 5386 |

El promedio de FPS por bloque subió **48,9 %**. El promedio de los p99 bajó de **31,49 a 16,80 ms**. El p99 es el tiempo por debajo del cual cae aproximadamente el 99 % de los cuadros. Un valor menor indica menos demora en el extremo lento de la distribución.

El tiempo de CPU del hilo que envía trabajo gráfico (RHI) bajó de 21,38 a 11,63 ms por cuadro. La caída simultánea del trabajo de geometría y la respuesta repetida al interruptor apuntan al coste de volver a dibujar sombras en esa vista. El límite de 60 impide medir cuánto margen quedaba. Estos datos no descartan tirones por carga de recursos, texturas u otras causas al desplazarse.

### Reproducción

1. Mantené constantes la partida, cámara, calidad, límite y demás mods. Esperá a que finalicen las cargas. Confirmá que el valor inicial de la caché sea 0.
2. Registrá tiempos de cuadro con MangoHud. Alterná apagada, encendida, apagada, encendida y apagada durante unos 12 segundos por bloque. Verificá cada cambio. El ensayo original automatizó los cambios. El atajo permite repetirlos manualmente.
3. Descartá los primeros 2 s y los últimos 0,25 s de cada bloque. El CSV conserva los cuadros seleccionados en orden, sin horas de captura. Calculá FPS como 1000 dividido por el tiempo medio en ms. Para p99, interpolá linealmente en la posición 0,99 × (N − 1) de los tiempos ordenados desde cero.
4. Promediá los resultados de los bloques de cada estado con el mismo peso y redondeá al final. Repetí en otras vistas y en movimiento. Para estudiar tirones, compará recorridos equivalentes y separá las pasadas con cachés frías y calientes.

Los datos por cuadro permiten verificar FPS y p99. Las demás métricas se publican agregadas. RHI se estimó dividiendo el incremento del tiempo de CPU del hilo por los cuadros presentados. Los tiempos de geometría, profundidad y ensamblado se estimaron multiplicando la ocupación media de contadores GRBM por la duración media de cuadro. Pueden solaparse entre sí y con la CPU. Los picos de memoria y eventos consideran el bloque completo.

## Tirones de carga y shaders

Dos recorridos de 90 s con SH2Fluidez y `r.CreateShadersOnLoad=1`. Se añadió el paquete de shaders al segundo.

| Métrica | Sin paquete | Con paquete |
|---|---:|---:|
| FPS | 50,58 | 53,80 |
| p99 en ms | 31,37 | 31,32 |
| Peor cuadro en ms | 43,34 | 45,38 |
| Cuadros de más de 33,33 ms | 21 | 19 |
| Cuadros de más de 50 ms | 0 | 0 |
| Eventos de carga | 32 | 25 |
| Muestras de render con Oodle | 88/26458 | 20/24579 |

En la primera carga del sector 05, desde 0,5 s antes hasta 1,5 s después, hubo cinco cargas equivalentes. El máximo bajó de 43,34 a 23,31 ms y los cuadros sobre 33,33 ms pasaron de tres a cero. Las muestras del hilo de render con Oodle bajaron de 65/707 a 10/677. Son muestras de pilas, no recuentos de llamadas.

Hay indicios de una mejora local. El peor cuadro del recorrido completo empeoró y cambiaron el trayecto, las cargas y el estado de las cachés. No se puede atribuir al paquete la diferencia global de FPS ni sumar este resultado al de sombras. Los registros completos de perfilado se excluyeron por privacidad.
