from enum import Enum
from dataclasses import dataclass
import random

class Color(Enum):
    VERDE = 0
    ROJO = 1
    NEGRO = 2

@dataclass(frozen=True)
class Casillero:
    numero: int
    color: Color

rojos = {
    1, 3, 5, 7, 9, 12, 14, 16, 18,
    19, 21, 23, 25, 27, 30, 32, 34, 36
}

negros = {
    2, 4, 6, 8, 10, 11, 13, 15, 17,
    20, 22, 24, 26, 28, 29, 31, 33, 35
}
colores = [Color.ROJO, Color.VERDE, Color.NEGRO]
def crear_ruleta_europea():
    ruleta = []

    ruleta.append(Casillero(0, Color.VERDE))

    for n in range(1, 37):
        if n in rojos:
            color = Color.ROJO
        else:
            color = Color.NEGRO
        ruleta.append(Casillero(n, color))

    return ruleta


def girar_ruleta():
    return random.choice(crear_ruleta_europea())

def determinar_ganancia(apuesta, valor_apuesta, tipo_apuesta, numero_ganador):
    print(f"apuesta {apuesta}")
    print(f"tipo_apuesta {tipo_apuesta}")
    print(f"numero_ganador {numero_ganador.numero}")
    print(f"numero_ganador color name {numero_ganador.color.name}")
    print(f"numero_ganador color {numero_ganador.color}")
    if tipo_apuesta == 1:  # Pleno
        if numero_ganador.numero == int(apuesta):
            return valor_apuesta * 35
        else:
            return 0
    elif tipo_apuesta == 2:  # Rojo/Negro
        if numero_ganador.color.name == apuesta.upper():
            return valor_apuesta * 2
        else:
            return 0
    elif tipo_apuesta == 3:  # Par o impar
        if numero_ganador.numero % 2 == 0:
            return valor_apuesta * 2
        else:
            return 0

tipo_apuesta = int(input(f"""Ingresa el tipo de apuesta: 
                        1) Pleno
                        2) Rojo/Negro
                        3) Par o impar 
                     """))
if(tipo_apuesta < 1 or tipo_apuesta > 3):
    print("Tipo de apuesta no válido")
    exit()
apuesta =(input("Ingresa tu apuesta: "))
valor_apuesta = int((input("Ingresa el valor de la apuesta: ")))
print(f"Has apostado {apuesta}")
numero_ganador = girar_ruleta()
print(f"El número ganador es: {numero_ganador.numero} ({numero_ganador.color.name})")
ganancia = determinar_ganancia(apuesta, valor_apuesta, tipo_apuesta, numero_ganador)
print(f"Tu ganancia es: {ganancia}")
