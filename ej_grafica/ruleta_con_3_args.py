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

# Parámetros teóricos de la distribución uniforme discreta [0, 36]
b = NUMEROS_RULETA - 1  # máximo número (36)
a = 0  # mínimo número (0)
MEDIA_TEORICA_DIST_UNIFORME: float = (a + b) / 2  # 18.0
VARIANZA_TEORICA_DIST_UNIFORME: float = ((b - a + 1)**2 - 1) / 12
DESV_TEORICA_DIST_UNIFORME: float = np.sqrt(VARIANZA_TEORICA_DIST_UNIFORME)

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


def simular_corrida(tiradas: int, numero_elegido: int) -> Tuple[List[float], List[int], List[float]]:
    """
    Simula una corrida y retorna frecuencias relativas acumuladas, resultados y varianzas acumuladas.
    
    Calcula la varianza de forma incremental usando el algoritmo de Welford para estabilidad numérica.
    
    Args:
        tiradas: Número de tiradas en la corrida
        numero_elegido: Número de la ruleta a seguir
        
    Returns:
        Tupla con (frecuencias_relativas_acumuladas, resultados_de_tiradas, varianzas_acumuladas)
    """
    frecuencias_acumuladas: List[float] = []
    varianzas_acumuladas: List[float] = []
    contador: int = 0
    resultados: List[int] = []
    
    # Variables para cálculo incremental de varianza (Welford)
    mean: float = 0.0
    M2: float = 0.0
    
    for i in range(1, tiradas + 1):
        resultado: int = girar_ruleta()
        resultados.append(resultado)
        
        # Actualizar frecuencia
        if resultado == numero_elegido:
            contador += 1
        frec_relativa: float = contador / i
        frecuencias_acumuladas.append(frec_relativa)
        
        # Actualizar varianza incremental usando Welford
        delta: float = resultado - mean
        mean += delta / i
        delta2: float = resultado - mean
        M2 += delta * delta2
        
        # Calcular varianza muestral (n-1)
        variance: float = M2 / i if i > 1 else 0.0
        varianzas_acumuladas.append(variance)
    
    return frecuencias_acumuladas, resultados, varianzas_acumuladas

# Ejecutar todas las corridas
frec_acum_nro_todas_corridas: List[List[float]] = []
varianzas_acum_todas_corridas: List[List[float]] = []
medias_corridas: List[float] = []  # Medias de cada corrida para demostrar TCL
todos_los_resultados: List[int] = []  # Recopilar todos los resultados para el histograma

for corrida_num in range(c):
    frecuencias, resultados, varianzas = simular_corrida(t, n)
    frec_acum_nro_todas_corridas.append(frecuencias)
    varianzas_acum_todas_corridas.append(varianzas)
    todos_los_resultados.extend(resultados)  # Agregar resultados a la lista total
    
    # Calcular media de la corrida para TCL
    media_corrida: float = np.mean(resultados)
    medias_corridas.append(media_corrida)


# print(f"todas_las_corridas: {todas_las_corridas}")
fig, axs = plt.subplots(nrows=2, ncols=2, figsize=(20, 12)) # 4 subgráficas en grid 2x2
ax_convergencia_esperanza = axs[0, 0]
ax_distribucion_var_aleatoria = axs[0, 1]
ax_convergencia_varianza = axs[1, 0]
ax_tcl = axs[1, 1]
# figsize (inches)

# ==================== GRÁFICO 1: CONVERGENCIA DE FRECUENCIAS ====================
# Graficar cada corrida
x: np.ndarray = np.arange(1, t + 1)
for idx, frec_acum in enumerate(frec_acum_nro_todas_corridas):
    # print(f"Corrida :  {corrida}")
    label: str | None = f'Corrida {idx + 1}' if c <= 5 else None
    ax_convergencia_esperanza.plot(x, frec_acum, alpha=0.6, label=label)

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
ax_distribucion_var_aleatoria.legend(loc='best')
ax_distribucion_var_aleatoria.grid(True, alpha=0.3, axis='y')


# ==================== GRÁFICO 3: CONVERGENCIA DE LA VARIANZA ====================
# Graficar varianzas acumuladas para cada corrida
for idx, varianzas in enumerate(varianzas_acum_todas_corridas):
    label: str | None = f'Corrida {idx + 1}' if c <= 5 else None
    ax_convergencia_varianza.plot(x, varianzas, alpha=0.6, label=label)

# Graficar la varianza teórica esperada
ax_convergencia_varianza.axhline(y=VARIANZA_TEORICA_DIST_UNIFORME, color='red', linestyle='--', linewidth=2, 
            label=f'Varianza Teórica: {VARIANZA_TEORICA_DIST_UNIFORME:.4f}')

ax_convergencia_varianza.set_xlabel('Tiradas')
ax_convergencia_varianza.set_ylabel('Varianza Acumulada')
ax_convergencia_varianza.set_title(f'Convergencia de Varianza\n{c} Corridas de {t} Tiradas')
ax_convergencia_varianza.legend(loc='best', fontsize=9)
ax_convergencia_varianza.grid(True, alpha=0.3)


# ==================== GRÁFICO 4: TEOREMA CENTRAL DEL LÍMITE ====================
# Parámetros para la distribución de medias muestrales según TCL
media_observada_medias: float = np.mean(medias_corridas)
desv_observada_medias: float = np.std(medias_corridas, ddof=1) if len(medias_corridas) > 1 else 0.0

# Parámetros teóricos según TCL
media_teorica_medias: float = MEDIA_TEORICA_DIST_UNIFORME
desv_teorica_medias: float = DESV_TEORICA_DIST_UNIFORME / np.sqrt(t)  # Error estándar

# Crear histograma de medias de corridas
ax_tcl.hist(medias_corridas, bins=max(5, int(np.sqrt(c))), density=True, alpha=0.6, 
            color='steelblue', edgecolor='black', linewidth=0.5, label='Medias observadas')

# Rango para las curvas normales
x_tcl: np.ndarray = np.linspace(min(medias_corridas) - 2, max(medias_corridas) + 2, 200)

# Distribución normal teórica según TCL
dist_teorica_tcl: np.ndarray = stats.norm.pdf(x_tcl, media_teorica_medias, desv_teorica_medias)
ax_tcl.plot(x_tcl, dist_teorica_tcl, 'r-', linewidth=2.5, 
            label=f'TCL Teórico: μ={media_teorica_medias:.2f}, σ={desv_teorica_medias:.4f}')

# Distribución normal observada
dist_observada_tcl: np.ndarray = stats.norm.pdf(x_tcl, media_observada_medias, desv_observada_medias)
ax_tcl.plot(x_tcl, dist_observada_tcl, 'g-', linewidth=2.5, 
            label=f'Observado: μ={media_observada_medias:.2f}, σ={desv_observada_medias:.4f}')

ax_tcl.set_xlabel('Media de Tiradas')
ax_tcl.set_ylabel('Densidad de Probabilidad')
ax_tcl.set_title(f'Teorema Central del Límite\nDistribución de Medias ({c} corridas de {t} tiradas)')
ax_tcl.legend(loc='best', fontsize=9)
ax_tcl.grid(True, alpha=0.3, axis='y')


# ==================== GUARDAR GRÁFICA EN DIRECTORIO LOCAL ====================
directorio_actual: str = os.getcwd()
directorio_destino: str = os.path.join(directorio_actual, "graficos_ruleta")
nombre_archivo: str = generar_nombre_archivo(t, c, n)
ruta_completa: str = guardar_grafico(fig, directorio_destino, nombre_archivo)
print(f"Gráfica guardada en: {ruta_completa}")

plt.show()

