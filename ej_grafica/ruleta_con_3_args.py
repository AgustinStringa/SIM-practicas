import sys
import os
import random
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors
import uuid
from scipy import stats
from typing import List, Tuple, Dict

# Ingreso por consola de parámetros para la simulación
# Ejemplo: python ruleta_con_2_args.py -t 100 -c 5 -n 12
# -t: cantidad de tiradas por corrida
# -c: cantidad de corridas
# -n: número elegido de la ruleta

t: int = int(sys.argv[sys.argv.index("-t") + 1])  # tiradas por corrida
c: int = int(sys.argv[sys.argv.index("-c") + 1])  # cantidad de corridas
n: int = int(sys.argv[sys.argv.index("-n") + 1])  # número elegido

# Constantes
NUMEROS_RULETA: int = 37  # Números del 0 al 36
FRECUENCIA_ESPERADA: float = 1 / NUMEROS_RULETA  # ~0.027


def generar_nombre_archivo(tiradas: int, corridas: int, numero: int) -> str:
    """Genera un nombre de archivo único para la imagen de la gráfica."""
    return f'ruleta_t{tiradas}_c{corridas}_n{numero}-{uuid.uuid4()}.png'


def guardar_grafico(fig: plt.Figure, directorio_destino: str, nombre_archivo: str, dpi: int = 300) -> str:
    """Guarda la figura en el directorio destino y devuelve la ruta completa."""
    if not os.path.exists(directorio_destino):
        os.makedirs(directorio_destino)
    ruta_completa: str = os.path.join(directorio_destino, nombre_archivo)
    fig.savefig(ruta_completa, dpi=dpi, bbox_inches='tight')
    return ruta_completa


def crear_ruleta() -> List[int]:
    """Crea una ruleta con números del 0 al 36"""
    return list(range(NUMEROS_RULETA))


def girar_ruleta() -> int:
    """Realiza un giro de la ruleta"""
    return random.choice(crear_ruleta())


def simular_corrida(tiradas: int, numero_elegido: int) -> Tuple[List[float], List[int]]:
    """
    Simula una corrida y retorna las frecuencias relativas acumuladas y todos los resultados
    
    Args:
        tiradas: Número de tiradas en la corrida
        numero_elegido: Número de la ruleta a seguir
        
    Returns:
        Tupla con (frecuencias_relativas_acumuladas, resultados_de_tiradas)
    """
    frecuencias_acumuladas: List[float] = []
    contador: int = 0
    resultados: List[int] = []
    
    for i in range(1, tiradas + 1):
        resultado: int = girar_ruleta()
        resultados.append(resultado)
        if resultado == numero_elegido:
            contador += 1
        frec_relativa: float = contador / i
        frecuencias_acumuladas.append(frec_relativa)
    return frecuencias_acumuladas, resultados

# Ejecutar todas las corridas
frec_acum_nro_todas_corridas: List[List[float]] = []
todos_los_resultados: List[int] = []  # Recopilar todos los resultados para el histograma

for corrida_num in range(c):
    frecuencias, resultados = simular_corrida(t, n)
    frec_acum_nro_todas_corridas.append(frecuencias)
    todos_los_resultados.extend(resultados)  # Agregar resultados a la lista total


# print(f"todas_las_corridas: {todas_las_corridas}")
# Crear tres subgráficas
fig, (ax_convergencia_esperanza, ax_distribucion_var_aleatoria, ax_distribucion_campanas) = plt.subplots(1, 3, figsize=(20, 6)) # acepta parametros sharex, sharey para compartir datos para los ejes
# figsize (inches)

# ==================== GRÁFICO 1: CONVERGENCIA DE FRECUENCIAS ====================
# Graficar cada corrida
x: np.ndarray = np.arange(1, t + 1)
for idx, frec_acum in enumerate(frec_acum_nro_todas_corridas):
    # print(f"Corrida :  {corrida}")
    ax_convergencia_esperanza.plot(x, frec_acum, alpha=0.6, label=f'Corrida {idx + 1}')

# Graficar la frecuencia relativa esperada
colors = mcolors.TABLEAU_COLORS
ax_convergencia_esperanza.axhline(y=FRECUENCIA_ESPERADA, color='red', linestyle='--', linewidth=2, 
            label=f'Frecuencia Esperada: 1/37 ≈ {FRECUENCIA_ESPERADA:.4f}')

ax_convergencia_esperanza.set_xlabel('Tiradas')
ax_convergencia_esperanza.set_ylabel('Frecuencia Relativa')
ax_convergencia_esperanza.set_title(f'Convergencia de Frecuencias Relativas\n{c} Corridas de {t} Tiradas - Número: {n}')
ax_convergencia_esperanza.legend(loc='best', fontsize=9)
ax_convergencia_esperanza.grid(True, alpha=0.3)
ax_convergencia_esperanza.set_ylim(0, 1)

# ==================== GRÁFICO 2: DISTRIBUCIÓN DE LA VARIABLE ALEATORIA ====================
# Contar frecuencias de cada número
frecuencias_nums: Dict[int, int] = {}
for num in range(NUMEROS_RULETA):
    frecuencias_nums[num] = todos_los_resultados.count(num)

# Datos para el gráfico
numeros: List[int] = list(frecuencias_nums.keys())
frecuencias: List[int] = list(frecuencias_nums.values())
frecuencias_relativas_dist: List[float] = [f / len(todos_los_resultados) for f in frecuencias]

# Crear barras
bars = ax_distribucion_var_aleatoria.bar(numeros, frecuencias_relativas_dist, alpha=0.7, color='steelblue', edgecolor='black', linewidth=0.5)

# Graficar la frecuencia teórica esperada
frecuencia_teorica: float = FRECUENCIA_ESPERADA
ax_distribucion_var_aleatoria.axhline(y=frecuencia_teorica, color='red', linestyle='--', linewidth=2, 
            label=f'Frecuencia Teórica: 1/37 ≈ {frecuencia_teorica:.4f}')

ax_distribucion_var_aleatoria.set_xlabel('Números de la Ruleta')
ax_distribucion_var_aleatoria.set_ylabel('Frecuencia Relativa')
ax_distribucion_var_aleatoria.set_title(f'Distribución de la Variable Aleatoria Discreta\nTotal de tiradas: {len(todos_los_resultados)}')
ax_distribucion_var_aleatoria.set_xticks(range(NUMEROS_RULETA))
ax_distribucion_var_aleatoria.set_xticklabels(numeros, fontsize=8)
ax_distribucion_var_aleatoria.legend(loc='best')
ax_distribucion_var_aleatoria.grid(True, alpha=0.3, axis='y')

# ==================== GRÁFICO 3: DISTRIBUCIÓN NORMAL TEÓRICA VS OBSERVADA ====================
# Calcular parámetros observados
media_observada: float = np.mean(todos_los_resultados)
desv_observada: float = np.std(todos_los_resultados, ddof=1)

# Calcular parámetros teóricos para una distribución uniforme en [0, 36]
media_teorica: float = (0 + 36) / 2
varianza_teorica: float = ((36 - 0 + 1)**2 - 1) / 12
desv_teorica: float = np.sqrt(varianza_teorica)

# Crear histograma normalizado
ax_distribucion_campanas.hist(todos_los_resultados, bins=37, density=True, alpha=0.6, color='steelblue', 
         edgecolor='black', linewidth=0.5, label='Datos observados')

# Crear rango de valores para las curvas normales
x_range: np.ndarray = np.linspace(min(todos_los_resultados) - 5, max(todos_los_resultados) + 5, 200)

# Curva normal teórica
distribucion_teorica: np.ndarray = stats.norm.pdf(x_range, media_teorica, desv_teorica)
ax_distribucion_campanas.plot(x_range, distribucion_teorica, 'r-', linewidth=2.5, 
         label=f'Normal Teórica: μ={media_teorica:.2f}, σ={desv_teorica:.2f}')

# Curva normal observada
distribucion_observada: np.ndarray = stats.norm.pdf(x_range, media_observada, desv_observada)
ax_distribucion_campanas.plot(x_range, distribucion_observada, 'g-', linewidth=2.5, 
         label=f'Normal Observada: μ={media_observada:.2f}, σ={desv_observada:.2f}')

ax_distribucion_campanas.set_xlabel('Números de la Ruleta')
ax_distribucion_campanas.set_ylabel('Densidad de Probabilidad')
ax_distribucion_campanas.set_title(f'Distribución Normal: Teórica vs Observada\n{len(todos_los_resultados)} tiradas')
ax_distribucion_campanas.legend(loc='best')
ax_distribucion_campanas.grid(True, alpha=0.3, axis='y')


# Guardar la gráfica en el directorio actual
directorio_actual: str = os.getcwd()
directorio_destino: str = os.path.join(directorio_actual, "graficos_ruleta")
nombre_archivo: str = generar_nombre_archivo(t, c, n)
ruta_completa: str = guardar_grafico(fig, directorio_destino, nombre_archivo)
print(f"Gráfica guardada en: {ruta_completa}")

plt.show()

