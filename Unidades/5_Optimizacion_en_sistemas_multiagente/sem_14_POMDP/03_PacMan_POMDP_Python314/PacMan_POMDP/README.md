# Pac-Man en la niebla

Juego de escritorio por turnos para Tópicos en Ciencias de la Computación.
Recoge tres cerezas en un máximo de 60 turnos. El fantasma está oculto y se mueve con cada acción. Las paredes azules bloquean a ambos. La escala de color de los pasillos muestra la probabilidad estimada de encontrar al fantasma en cada celda.

## Instalación con Python 3.14

Instala CPython 3.14 de https://www.python.org/downloads/ y descomprime el ZIP. Abre una terminal en la carpeta que contiene main.py y requirements.txt. La primera instalación requiere internet. El juego luego funciona sin conexión y genera sus gráficos con PyGame.

### Windows 11 (PowerShell o CMD)

    py -3.14 --version
    py -3.14 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe main.py

### macOS y Linux

    python3.14 --version
    python3.14 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python main.py

En Linux, usa una sesión con escritorio gráfico. En los comandos posteriores, utiliza el mismo ejecutable del entorno virtual que corresponda a tu sistema.

## Controles

| Tecla | Efecto |
|---|---|
| Flechas o WASD | Avanzar una casilla. Chocar con una pared conserva el turno. |
| Espacio | Permanecer en la casilla y escanear. El fantasma se mueve antes de la lectura. |
| Tab | Alternar entre la predicción anterior a la lectura y la creencia actual del mismo turno. |
| V | Mostrar u ocultar la posición real para la discusión docente. |
| R | Reiniciar. Con semilla fija se reproduce la partida si se repiten las acciones. |
| Esc | Salir. |

Moverse o escanear cuesta 1 punto. Cada cereza suma 10. Una captura resta otros 20 puntos y termina la partida. Se gana recogiendo la tercera cereza, incluso en el turno 60. Los turnos avanzan con el teclado, así que puedes detener la discusión todo el tiempo que necesites.

## El modelo POMDP

El estado observable incluye al jugador, las frutas restantes y el turno. La posición del fantasma es el estado oculto. Inicialmente se sortea uniformemente entre las casillas que quedan a cuatro o más pasos del jugador. El fantasma avanza a una casilla vecina elegida con igual probabilidad. Todas las distancias se calculan siguiendo los pasillos.

1. Al moverse, el jugador puede entrar en la casilla del fantasma. Si sobrevive, esa casilla queda descartada como posición anterior del fantasma.
2. El fantasma se mueve. El filtro reparte la probabilidad de cada origen entre sus vecinos. Una segunda comprobación de supervivencia descarta la casilla del jugador como destino y normaliza la distribución. Este es el mapa de predicción que se consulta con Tab.
3. Solo al escanear hay una observación adicional. Si el fantasma está a tres pasos o menos, el radar dice CERCA con probabilidad 0,85. Cuando está más lejos, da esa misma lectura con probabilidad 0,15. La lectura LEJOS tiene las probabilidades complementarias.
4. Para cada celda, se multiplica la probabilidad predicha por la probabilidad de obtener la observación si el fantasma estuviese allí. Se divide por la suma de todos los pesos. El nuevo mapa suma 1.

El porcentaje «Prob. de estar cerca» suma la masa de todas las casillas a tres pasos o menos. El color llega a su máxima intensidad al 10 % por celda. En modo docente, ver la posición real no modifica el cálculo del filtro. El estudiante elige la política de juego.

## Actividad de 10 minutos

1. Inicia con la misma semilla en los equipos añadiendo `--semilla 42` al comando que ejecuta main.py.
2. Pulsa Espacio en el punto inicial. Con Tab, compara la masa de probabilidad cercana antes y después de la lectura. ¿Coincide ese porcentaje posterior con la fiabilidad del radar? Explica por qué puede ser diferente.
3. Divide la clase en dos grupos. Uno busca las cerezas por la ruta más corta. El otro decide cuándo gastar un turno en escanear. Repite con varias semillas y registra capturas, turnos y puntuaciones.
4. Usa V para contrastar una predicción con la posición real. Si la celda más probable estaba vacía, ¿era incorrecta la distribución?

## Archivos

- main.py contiene la ventana, los controles y los gráficos.
- modelo.py contiene el laberinto, el comportamiento del fantasma y la actualización bayesiana. Puedes modificar FIABILIDAD o RADIO en este archivo.
- requirements.txt fija pygame-ce, que proporciona el módulo Python llamado pygame.

Paquete y distribuciones para CPython 3.14: https://pypi.org/project/pygame-ce/2.5.8/
