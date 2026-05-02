import sys
import random
import matplotlib.pyplot as plt
import numpy as np
# Ingreso por consola de parámetros para la simulación 
# (cantidad de tiradas, corridas y número elegido, Ejemplo
# python -c XXX -n YYY -e ZZ).


# cantidad de tiradas, corridas (si la cantidad de tiradas es 100, cuando se hacen 100 tiradas en una corrida)

# voy a tener una estructura de datos de corridas, cada corrida va a tener una cantidad de tiradas, cada tirada va a tener un resultado (número que salió)


t = sys.argv[sys.argv.index("-t") + 1]
c = sys.argv[sys.argv.index("-c") + 1]
n = sys.argv[sys.argv.index("-n") + 1]


def crear_ruleta():
    ruleta = []
    for n in range(0, 37):
        ruleta.append(n)
    return ruleta


def girar_ruleta():
    return random.choice(crear_ruleta())    
# una corrida podria tener un listado de tiradas, cada tirada un resultado, y luego se puede analizar la corrida para ver cuantas veces salió el número elegido
# definir corridas
simulacion = [[] for i in range(int(c))]
frecuencias_relativas = []
for i in range(int(c)):
    for j in range(int(t)):
        resultado = girar_ruleta()
        simulacion[i].append(resultado)
    frec_relativa = simulacion[i].count(int(n)) / int(t)
    frecuencias_relativas.append(frec_relativa)


# crear grafica para mostrar las frecuencias relativas de cada corrida
x = np.arange(1, int(c) + 1)
y = frecuencias_relativas
plt.plot(x, frecuencias_relativas)
plt.xlabel('Corrida')
plt.ylabel('Frecuencia Relativa')
plt.title('Frecuencia Relativa del Número Elegido en Cada Corrida')
plt.xticks(x)
plt.ylim(0, 1)
plt.show()

