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

def generar_nombre_archivo(tiradas: int, corridas: int, numero: int, tipo: str = "") -> str:
    """Genera un nombre de archivo único para la imagen de la gráfica."""
    suf = f"_{tipo}" if tipo else ""
    return f'ruleta_t{tiradas}_c{corridas}_n{numero}{suf}-{uuid.uuid4()}.png'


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
    # return random.choice(crear_ruleta())
    return random.randint(0, NUMEROS_RULETA - 1)


def simular_corrida(tiradas: int, numero_elegido: int) -> Tuple[List[float], List[int], List[float], List[float]]:
    """
    Simula una corrida y retorna frecuencias relativas acumuladas, resultados, varianzas acumuladas y desvíos estándar acumuladas.
    
    Calcula la varianza y desvío estándar de forma incremental usando el algoritmo de Welford para estabilidad numérica.
    
    Args:
        tiradas: Número de tiradas en la corrida
        numero_elegido: Número de la ruleta a seguir
        
    Returns:
        Tupla con (frecuencias_relativas_acumuladas, resultados_de_tiradas, varianzas_acumuladas, desvios_estandar_acumulados)
    """
    frecuencias_acumuladas: List[float] = []
    varianzas_acumuladas: List[float] = []
    desvios_acumulados: List[float] = []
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
        desv_std: float = np.sqrt(variance)
        desvios_acumulados.append(desv_std)
    
    return frecuencias_acumuladas, resultados, varianzas_acumuladas, desvios_acumulados

# Ejecutar todas las corridas
frec_acum_nro_todas_corridas: List[List[float]] = []
varianzas_acum_todas_corridas: List[List[float]] = []
desvios_acum_todas_corridas: List[List[float]] = []
medias_corridas: List[float] = []  # Medias de cada corrida para demostrar TCL
todos_los_resultados: List[int] = []  # Recopilar todos los resultados para el histograma

for corrida_num in range(c):
    frecuencias, resultados, varianzas, desvios = simular_corrida(t, n)
    frec_acum_nro_todas_corridas.append(frecuencias)
    varianzas_acum_todas_corridas.append(varianzas)
    desvios_acum_todas_corridas.append(desvios)
    todos_los_resultados.extend(resultados)  # Agregar resultados a la lista total
    
    # Calcular media de la corrida para TCL
    media_corrida: float = np.mean(resultados)
    medias_corridas.append(media_corrida)


def generar_graficos(separate_figures: bool = True) -> None:
    """
    Genera y guarda los gráficos de la simulación de ruleta.
    
    Args:
        separate_figures: Si True, genera figuras separadas para cada gráfico.
                          Si False, genera un grid de 2x3 con todos los gráficos.
    """
    directorio_actual: str = os.getcwd()
    directorio_destino: str = os.path.join(directorio_actual, "graficos_ruleta")
    
    if separate_figures:
        # Crear 5 figuras separadas
        x = np.arange(1, t + 1)
        
        # 1. Convergencia de Frecuencias
        fig1, ax1 = plt.subplots(figsize=(10, 6))
        for idx, frec_acum in enumerate(frec_acum_nro_todas_corridas):
            label = f'Corrida {idx + 1}' if c <= 5 else None
            ax1.plot(x, frec_acum, alpha=0.6, label=label)
        ax1.axhline(y=FRECUENCIA_ESPERADA, color='red', linestyle='--', linewidth=2, 
                    label=f'Frecuencia Esperada: 1/37 ≈ {FRECUENCIA_ESPERADA:.4f}')
        ax1.set_xlabel('Tiradas')
        ax1.set_ylabel('Frecuencia Relativa')
        ax1.set_title(f'Convergencia de Frecuencias Relativas\n{c} Corridas de {t} Tiradas - Número: {n}')
        ax1.legend(loc='best', fontsize=9)
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, 1)
        nombre_archivo1 = generar_nombre_archivo(t, c, n, "freq")
        ruta_completa1 = guardar_grafico(fig1, directorio_destino, nombre_archivo1)
        print(f"Gráfica de frecuencias guardada en: {ruta_completa1}")
        
        # 2. Distribución de la Variable Aleatoria
        fig2, ax2 = plt.subplots(figsize=(10, 6))
        frecuencias_nums = {}
        for num in range(NUMEROS_RULETA):
            frecuencias_nums[num] = todos_los_resultados.count(num)
        numeros = list(frecuencias_nums.keys())
        frecuencias = list(frecuencias_nums.values())
        frecuencias_relativas_dist = [f / len(todos_los_resultados) for f in frecuencias]
        ax2.bar(numeros, frecuencias_relativas_dist, alpha=0.7, color='steelblue', edgecolor='black', linewidth=0.5)
        ax2.axhline(y=FRECUENCIA_ESPERADA, color='red', linestyle='--', linewidth=2, 
                    label=f'Frecuencia Teórica: 1/37 ≈ {FRECUENCIA_ESPERADA:.4f}')
        ax2.set_xlabel('Números de la Ruleta')
        ax2.set_ylabel('Frecuencia Relativa')
        ax2.set_title(f'Distribución de la Variable Aleatoria Discreta\nTotal de tiradas: {len(todos_los_resultados)}')
        ax2.legend(loc='best')
        ax2.grid(True, alpha=0.3, axis='y')
        nombre_archivo2 = generar_nombre_archivo(t, c, n, "dist")
        ruta_completa2 = guardar_grafico(fig2, directorio_destino, nombre_archivo2)
        print(f"Gráfica de distribución guardada en: {ruta_completa2}")
        
        # 3. Convergencia de Varianza
        fig3, ax3 = plt.subplots(figsize=(10, 6))
        for idx, varianzas in enumerate(varianzas_acum_todas_corridas):
            label = f'Corrida {idx + 1}' if c <= 5 else None
            ax3.plot(x, varianzas, alpha=0.6, label=label)
        ax3.axhline(y=VARIANZA_TEORICA_DIST_UNIFORME, color='red', linestyle='--', linewidth=2, 
                    label=f'Varianza Teórica: {VARIANZA_TEORICA_DIST_UNIFORME:.4f}')
        ax3.set_xlabel('Tiradas')
        ax3.set_ylabel('Varianza Acumulada')
        ax3.set_title(f'Convergencia de Varianza\n{c} Corridas de {t} Tiradas')
        ax3.legend(loc='best', fontsize=9)
        ax3.grid(True, alpha=0.3)
        nombre_archivo3 = generar_nombre_archivo(t, c, n, "var")
        ruta_completa3 = guardar_grafico(fig3, directorio_destino, nombre_archivo3)
        print(f"Gráfica de varianza guardada en: {ruta_completa3}")
        
        # 4. Convergencia del Desvío Estándar
        fig4, ax4 = plt.subplots(figsize=(10, 6))
        for idx, desvios in enumerate(desvios_acum_todas_corridas):
            label = f'Corrida {idx + 1}' if c <= 5 else None
            ax4.plot(x, desvios, alpha=0.6, label=label)
        ax4.axhline(y=DESV_TEORICA_DIST_UNIFORME, color='red', linestyle='--', linewidth=2, 
                    label=f'Desvío Estándar Teórico: {DESV_TEORICA_DIST_UNIFORME:.4f}')
        ax4.set_xlabel('Tiradas')
        ax4.set_ylabel('Desvío Estándar Acumulado')
        ax4.set_title(f'Convergencia del Desvío Estándar\n{c} Corridas de {t} Tiradas')
        ax4.legend(loc='best', fontsize=9)
        ax4.grid(True, alpha=0.3)
        nombre_archivo4 = generar_nombre_archivo(t, c, n, "desv")
        ruta_completa4 = guardar_grafico(fig4, directorio_destino, nombre_archivo4)
        print(f"Gráfica de desvío estándar guardada en: {ruta_completa4}")
        
        # 5. Teorema Central del Límite
        fig5, ax5 = plt.subplots(figsize=(10, 6))
        media_observada_medias = np.mean(medias_corridas)
        desv_observada_medias = np.std(medias_corridas, ddof=1) if len(medias_corridas) > 1 else 0.0
        media_teorica_medias = MEDIA_TEORICA_DIST_UNIFORME
        desv_teorica_medias = DESV_TEORICA_DIST_UNIFORME / np.sqrt(t)
        ax5.hist(medias_corridas, bins=max(5, int(np.sqrt(c))), density=True, alpha=0.6, 
                 color='steelblue', edgecolor='black', linewidth=0.5, label='Medias observadas')
        x_tcl = np.linspace(min(medias_corridas) - 2, max(medias_corridas) + 2, 200)
        dist_teorica_tcl = stats.norm.pdf(x_tcl, media_teorica_medias, desv_teorica_medias)
        ax5.plot(x_tcl, dist_teorica_tcl, 'r-', linewidth=2.5, 
                 label=f'TCL Teórico: μ={media_teorica_medias:.2f}, σ={desv_teorica_medias:.4f}')
        dist_observada_tcl = stats.norm.pdf(x_tcl, media_observada_medias, desv_observada_medias)
        ax5.plot(x_tcl, dist_observada_tcl, 'g-', linewidth=2.5, 
                 label=f'Observado: μ={media_observada_medias:.2f}, σ={desv_observada_medias:.4f}')
        ax5.set_xlabel('Media de Tiradas')
        ax5.set_ylabel('Densidad de Probabilidad')
        ax5.set_title(f'Teorema Central del Límite\nDistribución de Medias ({c} corridas de {t} tiradas)')
        ax5.legend(loc='best', fontsize=9)
        ax5.grid(True, alpha=0.3, axis='y')
        nombre_archivo5 = generar_nombre_archivo(t, c, n, "tcl")
        ruta_completa5 = guardar_grafico(fig5, directorio_destino, nombre_archivo5)
        print(f"Gráfica de TCL guardada en: {ruta_completa5}")
        
    else:
        # Grid de 2x3
        fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(20, 12))
        ax_freq = axs[0, 0]
        ax_dist = axs[0, 1]
        ax_var = axs[0, 2]
        ax_desv = axs[1, 0]
        ax_tcl = axs[1, 1]
        # axs[1, 2] vacío
        
        x = np.arange(1, t + 1)
        
        # Convergencia de Frecuencias
        for idx, frec_acum in enumerate(frec_acum_nro_todas_corridas):
            label = f'Corrida {idx + 1}' if c <= 5 else None
            ax_freq.plot(x, frec_acum, alpha=0.6, label=label)
        ax_freq.axhline(y=FRECUENCIA_ESPERADA, color='red', linestyle='--', linewidth=2, 
                        label=f'Frecuencia Esperada: 1/37 ≈ {FRECUENCIA_ESPERADA:.4f}')
        ax_freq.set_xlabel('Tiradas')
        ax_freq.set_ylabel('Frecuencia Relativa')
        ax_freq.set_title(f'Convergencia de Frecuencias Relativas\n{c} Corridas de {t} Tiradas - Número: {n}')
        ax_freq.legend(loc='best', fontsize=9)
        ax_freq.grid(True, alpha=0.3)
        ax_freq.set_ylim(0, 1)
        
        # Distribución de la Variable Aleatoria
        frecuencias_nums = {}
        for num in range(NUMEROS_RULETA):
            frecuencias_nums[num] = todos_los_resultados.count(num)
        numeros = list(frecuencias_nums.keys())
        frecuencias = list(frecuencias_nums.values())
        frecuencias_relativas_dist = [f / len(todos_los_resultados) for f in frecuencias]
        ax_dist.bar(numeros, frecuencias_relativas_dist, alpha=0.7, color='steelblue', edgecolor='black', linewidth=0.5)
        ax_dist.axhline(y=FRECUENCIA_ESPERADA, color='red', linestyle='--', linewidth=2, 
                        label=f'Frecuencia Teórica: 1/37 ≈ {FRECUENCIA_ESPERADA:.4f}')
        ax_dist.set_xlabel('Números de la Ruleta')
        ax_dist.set_ylabel('Frecuencia Relativa')
        ax_dist.set_title(f'Distribución de la Variable Aleatoria Discreta\nTotal de tiradas: {len(todos_los_resultados)}')
        ax_dist.legend(loc='best')
        ax_dist.grid(True, alpha=0.3, axis='y')
        
        # Convergencia de Varianza
        for idx, varianzas in enumerate(varianzas_acum_todas_corridas):
            label = f'Corrida {idx + 1}' if c <= 5 else None
            ax_var.plot(x, varianzas, alpha=0.6, label=label)
        ax_var.axhline(y=VARIANZA_TEORICA_DIST_UNIFORME, color='red', linestyle='--', linewidth=2, 
                       label=f'Varianza Teórica: {VARIANZA_TEORICA_DIST_UNIFORME:.4f}')
        ax_var.set_xlabel('Tiradas')
        ax_var.set_ylabel('Varianza Acumulada')
        ax_var.set_title(f'Convergencia de Varianza\n{c} Corridas de {t} Tiradas')
        ax_var.legend(loc='best', fontsize=9)
        ax_var.grid(True, alpha=0.3)
        
        # Convergencia del Desvío Estándar
        for idx, desvios in enumerate(desvios_acum_todas_corridas):
            label = f'Corrida {idx + 1}' if c <= 5 else None
            ax_desv.plot(x, desvios, alpha=0.6, label=label)
        ax_desv.axhline(y=DESV_TEORICA_DIST_UNIFORME, color='red', linestyle='--', linewidth=2, 
                        label=f'Desvío Estándar Teórico: {DESV_TEORICA_DIST_UNIFORME:.4f}')
        ax_desv.set_xlabel('Tiradas')
        ax_desv.set_ylabel('Desvío Estándar Acumulado')
        ax_desv.set_title(f'Convergencia del Desvío Estándar\n{c} Corridas de {t} Tiradas')
        ax_desv.legend(loc='best', fontsize=9)
        ax_desv.grid(True, alpha=0.3)
        
        # Teorema Central del Límite
        media_observada_medias = np.mean(medias_corridas)
        desv_observada_medias = np.std(medias_corridas, ddof=1) if len(medias_corridas) > 1 else 0.0
        media_teorica_medias = MEDIA_TEORICA_DIST_UNIFORME
        desv_teorica_medias = DESV_TEORICA_DIST_UNIFORME / np.sqrt(t)
        ax_tcl.hist(medias_corridas, bins=max(5, int(np.sqrt(c))), density=True, alpha=0.6, 
                    color='steelblue', edgecolor='black', linewidth=0.5, label='Medias observadas')
        x_tcl = np.linspace(min(medias_corridas) - 2, max(medias_corridas) + 2, 200)
        dist_teorica_tcl = stats.norm.pdf(x_tcl, media_teorica_medias, desv_teorica_medias)
        ax_tcl.plot(x_tcl, dist_teorica_tcl, 'r-', linewidth=2.5, 
                    label=f'TCL Teórico: μ={media_teorica_medias:.2f}, σ={desv_teorica_medias:.4f}')
        dist_observada_tcl = stats.norm.pdf(x_tcl, media_observada_medias, desv_observada_medias)
        ax_tcl.plot(x_tcl, dist_observada_tcl, 'g-', linewidth=2.5, 
                    label=f'Observado: μ={media_observada_medias:.2f}, σ={desv_observada_medias:.4f}')
        ax_tcl.set_xlabel('Media de Tiradas')
        ax_tcl.set_ylabel('Densidad de Probabilidad')
        ax_tcl.set_title(f'Teorema Central del Límite\nDistribución de Medias ({c} corridas de {t} tiradas)')
        ax_tcl.legend(loc='best', fontsize=9)
        ax_tcl.grid(True, alpha=0.3, axis='y')
        
        nombre_archivo = generar_nombre_archivo(t, c, n)
        ruta_completa = guardar_grafico(fig, directorio_destino, nombre_archivo)
        print(f"Gráfica guardada en: {ruta_completa}")
    
    plt.show()


# Generar gráficos
generar_graficos(separate_figures=True)

