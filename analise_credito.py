import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from bcb import sgs

print("--- Iniciando Projeto: Dashboard de Cenários de Crédito ---")

# --- 1. COLETA DE DADOS (Duas séries para correlação) ---
# A área de Cenários cruza dados. Vamos buscar Inadimplência E Selic.

codigos_sgs = {
    'InadimplenciaPF': 21082, # Inadimplência PF
    'Selic': 432               # Selic Meta
}

# CORREÇÃO: Ajustamos a data de início para 2016 para respeitar o limite de 10 anos
# da API para séries diárias (como a Selic).
data_inicio = '2016-01-01'

print(f"Buscando dados do BCB (Inadimplência e Selic) a partir de {data_inicio}...")

try:
    df_sgs = sgs.get(codigos_sgs, start=data_inicio)
except Exception as e:
    print(f"Erro ao buscar dados: {e}")
    exit()

# --- 2. MANIPULAÇÃO DE DADOS (Data Wrangling Nível BI) ---
# A Selic é diária e a Inadimplência é mensal.
# Vamos tratar os dados para que fiquem na mesma "granularidade" (mensal).

# 1. Forward fill (ffill) na Selic para preencher fins de semana
df_sgs['Selic'] = df_sgs['Selic'].ffill()

# 2. Resample (Reamostrar) os dados para o Fim do Mês (M) e pegar a última cotação
df = df_sgs.resample('M').last()

# 3. Calcular métricas de BI
df['Tendencia_12M'] = df['InadimplenciaPF'].rolling(window=12).mean()
# Variação mensal (para o histograma de volatilidade)
df['Variacao_Mensal'] = df['InadimplenciaPF'].diff()

# 4. Limpar NaNs gerados pelo rolling() e diff()
df = df.dropna()

print("Manipulação e cálculo de métricas concluídos.")

# --- 3. CÁLCULO DOS KPIs (Para os "Cartões") ---
kpi_atual = df['InadimplenciaPF'].iloc[-1]
kpi_media_hist = df['InadimplenciaPF'].mean()
kpi_pico_risco = df['InadimplenciaPF'].max()
kpi_media_tend_12m = df['Tendencia_12M'].mean()


# --- 4. VISUALIZAÇÃO (O "Dashboard" 2x2) ---
print("Gerando o Dashboard (estilo BI)...")

# Usar um estilo de fundo escuro, similar ao Power BI
plt.style.use('dark_background')

# Criar a grade 2x2
fig, ax = plt.subplots(2, 2, figsize=(20, 12), gridspec_kw={'height_ratios': [1, 1]})

# Título Geral do Dashboard
fig.suptitle('Dashboard de Cenários de Crédito - Inadimplência (PF)', fontsize=24, y=1.03, color='white', fontweight='bold')

# --- VISUAL 1: KPIs (Superior Esquerdo) ---
ax[0, 0].axis('off') # Remover eixos
ax[0, 0].set_title('Indicadores Chave (KPIs)', fontsize=18, color='cyan', fontweight='bold', pad=20)

# Função para adicionar KPIs com formatação de BI
def add_kpi(ax_kpi, valor, titulo, y_pos):
    ax_kpi.text(0.5, y_pos, f'{valor:.2f}%', ha='center', va='center', fontsize=36, color='white', fontweight='bold')
    ax_kpi.text(0.5, y_pos - 0.1, titulo, ha='center', va='center', fontsize=14, color='gray')

add_kpi(ax[0, 0], kpi_atual, 'Inadimplência Atual', 0.8)
add_kpi(ax[0, 0], kpi_pico_risco, 'Pico de Risco Histórico', 0.55)
add_kpi(ax[0, 0], kpi_media_hist, 'Média Histórica', 0.3)


# --- VISUAL 2: Série Temporal (Superior Direito) ---
ax[0, 1].set_title('Evolução vs. Tendência 12M', fontsize=18, color='cyan', fontweight='bold', pad=20)
ax[0, 1].plot(df.index, df['InadimplenciaPF'], label='Inadimplência Mensal', color='cyan', alpha=0.7, linestyle='--')
ax[0, 1].plot(df.index, df['Tendencia_12M'], label='Tendência (Média Móvel 12M)', color='red', linewidth=3)
ax[0, 1].legend(loc='best')
ax[0, 1].set_ylabel('Taxa (%)')


# --- VISUAL 3: Histograma (Inferior Esquerdo) ---
ax[1, 0].set_title('Distribuição da Variação Mensal (Volatilidade)', fontsize=18, color='cyan', fontweight='bold', pad=20)
ax[1, 0].hist(df['Variacao_Mensal'], bins=30, color='orange', alpha=0.7)
ax[1, 0].set_xlabel('Mudança p.p. em 1 Mês')
ax[1, 0].set_ylabel('Frequência')
ax[1, 0].axvline(df['Variacao_Mensal'].mean(), color='white', linestyle='--', linewidth=2, label='Média da Variação')
ax[1, 0].legend()


# --- VISUAL 4: Gráfico de Dispersão (Inferior Direito) ---
ax[1, 1].set_title('Análise de Cenário: Inadimplência vs. Selic', fontsize=18, color='cyan', fontweight='bold', pad=20)
ax[1, 1].scatter(df['Selic'], df['InadimplenciaPF'], alpha=0.5, color='magenta')
ax[1, 1].set_xlabel('Taxa Selic (%)')
ax[1, 1].set_ylabel('Inadimplência (%)')
ax[1, 1].grid(True, linestyle=':', alpha=0.5)


# --- Finalização ---
fig.text(0.5, -0.01, 'Fonte: Banco Central do Brasil (SGS 21082, 432)', ha='center', fontsize=12, color='gray')
plt.tight_layout(pad=3.0)
plt.show()

print("--- Dashboard gerado com sucesso! ---")