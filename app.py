# =============================================================================
# Círculo de Mohr com Critérios de Falha — Resistência dos Materiais
# Disciplina: Mecânica dos Materiais
# Convenção de sinal: τ que gira o elemento no sentido anti-horário → abaixo do eixo
# (convenção adotada pelo professor, igual ao livro Hibbeler)
# =============================================================================

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- Configuração da página ---
st.set_page_config(page_title="Círculo de Mohr", layout="wide")
st.title("Círculo de Mohr com Critérios de Falha")

# =============================================================================
# ENTRADAS DO USUÁRIO (barra lateral)
# =============================================================================
st.sidebar.header("Entradas")
sx  = st.sidebar.number_input("σx (MPa)", value=50.0)   # Tensão normal na face X
sy  = st.sidebar.number_input("σy (MPa)", value=-10.0)  # Tensão normal na face Y
txy = st.sidebar.number_input("τxy (MPa)", value=40.0)  # Tensão de cisalhamento
Sy  = st.sidebar.number_input("Sy — Resist. escoamento (MPa)", value=250.0)  # Limite de escoamento

# =============================================================================
# CÁLCULOS DO CÍRCULO DE MOHR
# =============================================================================

# Centro do círculo: média das tensões normais
centro = (sx + sy) / 2

# Raio do círculo: distância do centro ao ponto X
# R = √[ ((σx - σy)/2)² + τxy² ]
raio = np.sqrt(((sx - sy) / 2)**2 + txy**2)

# Tensões principais (onde τ = 0): pontos A e B no eixo σ
s1 = centro + raio   # Tensão principal máxima
s2 = centro - raio   # Tensão principal mínima

# Tensão máxima de cisalhamento = raio do círculo
tau_max = raio

# Resistência ao cisalhamento (critério de Tresca): Ssy = Sy / 2
Ssy = Sy / 2

# =============================================================================
# CRITÉRIOS DE FALHA
# =============================================================================

# Tensão equivalente de Von Mises (estado plano de tensão)
# σ_VM = √(σ1² - σ1·σ2 + σ2²)
vm = np.sqrt(s1**2 - s1*s2 + s2**2)

# Critério de Tresca: diferença entre tensões principais
# τmax = (σ1 - σ2) / 2  →  se > Ssy, falha
tresca = abs(s1 - s2)

# Verifica se o estado de tensão viola cada critério
falha_vm     = vm > Sy       # Von Mises falha se σ_VM > Sy
falha_tresca = tresca > Sy   # Tresca falha se (σ1 - σ2) > Sy

# =============================================================================
# ÂNGULO DO PLANO PRINCIPAL (θp)
# Onde τ = 0, ou seja, a reta diametral coincide com o eixo σ
# tan(2θp) = τxy / ((σx - σy)/2)
# =============================================================================
theta_p = round(np.degrees(0.5 * np.arctan2(txy, (sx - sy) / 2)), 1)

# Exibe θp calculado na sidebar
st.sidebar.markdown(f"**θp = {theta_p}°  →  2θp = {2*theta_p}°**")

# Slider de θ — o usuário pode girar o elemento de -90° a +90°
# θ = 0 → estado original (posição de X e Y)
# θ = θp → plano principal (τ = 0)
theta = st.sidebar.slider("θ (graus)", -90, 90, 0)

# =============================================================================
# GEOMETRIA DA RETA GIRATÓRIA NO CÍRCULO
# =============================================================================

# Ângulo polar do ponto X no círculo
# Convenção do professor: X fica em (σx, -τxy) → abaixo do eixo quando τxy > 0
angulo_X = np.arctan2(-txy, sx - centro)

# A reta gira 2θ no círculo para cada rotação θ no elemento físico
# Sentido: anti-horário no círculo (+2θ)
angulo_Xp = angulo_X + np.radians(2 * theta)

# Coordenadas de X' (estado rotacionado) na circunferência
Xp = (centro + raio * np.cos(angulo_Xp), raio * np.sin(angulo_Xp))

# Y' é o ponto diametralmente oposto a X' no círculo
Yp = (centro + raio * np.cos(angulo_Xp + np.pi), raio * np.sin(angulo_Xp + np.pi))

# Tensões lidas nos pontos X' e Y' (para exibir na interface)
sx_r  = Xp[0]   # σx' = abscissa de X'
txy_r = Xp[1]   # τx'y' = ordenada de X'

# =============================================================================
# PAINEL DE MÉTRICAS (topo da página)
# =============================================================================
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("σ1 (MPa)",     f"{s1:.2f}")
col2.metric("σ2 (MPa)",     f"{s2:.2f}")
col3.metric("τmax (MPa)",   f"{tau_max:.2f}")
col4.metric("σ_VM (MPa)",   f"{vm:.2f}",
            delta="FALHA" if falha_vm     else "Seguro", delta_color="inverse")
col5.metric("Tresca (MPa)", f"{tresca:.2f}",
            delta="FALHA" if falha_tresca else "Seguro", delta_color="inverse")

# Linha de informações do estado rotacionado
st.markdown(
    f"**θ = {theta}°** &nbsp;|&nbsp; "
    f"**2θ = {2*theta}°** &nbsp;|&nbsp; "
    f"**σx' = {sx_r:.2f} MPa** &nbsp;|&nbsp; "
    f"**τx'y' = {txy_r:.2f} MPa** &nbsp;|&nbsp; "
    f"**Centro = {centro:.2f} MPa** &nbsp;|&nbsp; "
    f"**Raio = {raio:.2f} MPa**"
)

# =============================================================================
# GRÁFICOS
# =============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Estilo escuro para ambos os gráficos
fig.patch.set_facecolor("#0e1117")
for ax in (ax1, ax2):
    ax.set_facecolor("#0e1117")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_edgecolor("#444")

# ── GRÁFICO 1: Círculo de Mohr ──────────────────────────────────────────────

# Desenha o círculo completo
angulos = np.linspace(0, 2*np.pi, 360)
ax1.plot(centro + raio*np.cos(angulos), raio*np.sin(angulos),
         color="#4FC3F7", lw=2, label="Círculo de Mohr")

# Eixos σ e τ
ax1.axhline(0, color="#888", lw=0.8)
ax1.axvline(0, color="#888", lw=0.8)

# Marca o centro C e as tensões principais σ1 e σ2 no eixo σ
ax1.plot(centro, 0, '+', color="white", ms=10, markeredgewidth=2, label=f"C = {centro:.1f}")
ax1.plot(s1, 0, '^', color="#CE93D8", ms=10, zorder=5, label=f"σ1 = {s1:.1f}")
ax1.plot(s2, 0, '^', color="#CE93D8", ms=10, zorder=5, label=f"σ2 = {s2:.1f}")

# Reta giratória: passa por X' e Y', gira conforme o slider de θ
ax1.plot([Xp[0], Yp[0]], [Xp[1], Yp[1]], color="#A5D6A7", lw=2, zorder=3)
ax1.plot(Xp[0], Xp[1], 's', color="#A5D6A7", ms=9, zorder=5,
         label=f"X' (σ={sx_r:.1f}, τ={txy_r:.1f})")
ax1.plot(Yp[0], Yp[1], 's', color="#80CBC4", ms=9, zorder=5, label="Y'")

# Rótulos X' e Y' ao lado dos pontos
offset = raio * 0.07
ax1.annotate("X'", xy=Xp, xytext=(Xp[0]+offset, Xp[1]-offset), color="#A5D6A7", fontsize=9)
ax1.annotate("Y'", xy=Yp, xytext=(Yp[0]+offset, Yp[1]+offset), color="#80CBC4", fontsize=9)

# Arco amarelo mostrando a rotação 2θ a partir de X original até X'
r_arco = raio * 0.38
arco = np.linspace(angulo_X, angulo_Xp, 60)
ax1.plot(centro + r_arco*np.cos(arco), r_arco*np.sin(arco), color="#FFD54F", lw=1.5)
mid = len(arco)//2
ax1.annotate(f"2θ={2*theta}°",
             xy=(centro + r_arco*1.35*np.cos(arco[mid]),
                 r_arco*1.35*np.sin(arco[mid])),
             color="#FFD54F", fontsize=9, ha="center")

ax1.set_xlabel("σ (MPa)")
ax1.set_ylabel("τ (MPa)")
ax1.set_title("Círculo de Mohr")
ax1.legend(fontsize=7.5, facecolor="#1e1e1e", labelcolor="white", loc="upper left")
ax1.set_aspect("equal")
ax1.grid(True, color="#333", lw=0.5)

# ── GRÁFICO 2: Espaço σ1–σ2 com envoltórias de falha ───────────────────────

# Limite dos eixos com margem de 40%
lim = max(abs(s1), abs(s2), Sy) * 1.4

# Envoltória de Von Mises: elipse no espaço σ1–σ2
# Equação: σ1² - σ1·σ2 + σ2² = Sy²
vm_theta = np.linspace(0, 2*np.pi, 360)
# Parametrização correta: rotaciona uma elipse alinhada aos eixos principais
# da forma quadrática s1² - s1·s2 + s2² = Sy² (autovalores 1.5 e 0.5)
a_vm = Sy / np.sqrt(0.5)   # semi-eixo maior, direção (1,1)
b_vm = Sy / np.sqrt(1.5)   # semi-eixo menor, direção (1,-1)
u_vm = a_vm * np.cos(vm_theta)
v_vm = b_vm * np.sin(vm_theta)
vm_ex = (u_vm + v_vm) / np.sqrt(2)
vm_ey = (u_vm - v_vm) / np.sqrt(2)
ax2.plot(vm_ex, vm_ey, color="#4FC3F7", lw=2, label="Von Mises")

# Envoltória de Tresca: hexágono no espaço σ1–σ2
# Definido pelos 6 vértices do hexágono de Tresca
hex_pts = np.array([
    [ Sy,  Sy], [ Sy,   0], [  0, -Sy],
    [-Sy, -Sy], [-Sy,   0], [  0,  Sy], [Sy, Sy]
])
ax2.plot(hex_pts[:,0], hex_pts[:,1], color="#FFD54F", lw=2, label="Tresca")

# Ponto do estado de tensão: verde = seguro, vermelho = falha
cor = "#EF5350" if (falha_vm or falha_tresca) else "#A5D6A7"
ax2.plot(s1, s2, 'o', color=cor, ms=12, zorder=5,
         label=f"Estado (σ1={s1:.1f}, σ2={s2:.1f})")

ax2.axhline(0, color="#888", lw=0.8)
ax2.axvline(0, color="#888", lw=0.8)
ax2.set_xlabel("σ1 (MPa)")
ax2.set_ylabel("σ2 (MPa)")
ax2.set_title("Critérios de Falha — espaço σ1–σ2")
ax2.legend(fontsize=9, facecolor="#1e1e1e", labelcolor="white")
ax2.set_xlim(-lim, lim)
ax2.set_ylim(-lim, lim)
ax2.set_aspect("equal")
ax2.grid(True, color="#333", lw=0.5)

# Renderiza os gráficos na página
st.pyplot(fig)

# =============================================================================
# RODAPÉ COM RESULTADOS ADICIONAIS
# =============================================================================
st.markdown("---")
st.markdown(
    f"**τmax = {tau_max:.2f} MPa** | "
    f"**Ssy = {Ssy:.2f} MPa** | "
    f"**Fator seg. VM = {Sy/vm:.2f}** | "
    f"**Fator seg. Tresca = {Sy/tresca:.2f}**"
)
