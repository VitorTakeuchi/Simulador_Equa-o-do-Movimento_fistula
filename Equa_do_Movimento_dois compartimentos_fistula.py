import numpy as np
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Simulador da Equação do Movimento",
    layout="wide"
)

st.title("Simulador Didático da Equação do Movimento")

st.markdown(
    """
Modelo baseado na **equação do movimento do sistema respiratório**:

Pulmão (compartimento 1):
"""
)

st.latex(r"P(t) = E\,V(t) + R\,\dot V(t) + \mathrm{PEEP}")

st.markdown(
    """
Extensão para **dois compartimentos em paralelo** (pulmão + fístula):

Fístula (compartimento 2):
"""
)

st.latex(r"\dot V_f(t) = \frac{P(t)}{R_f}")

dt = 0.01
t = np.arange(0, 20, dt)

st.sidebar.header("Parâmetros do Modelo")

E = st.sidebar.slider(
    "Elastância (E) [cmH₂O/L]", 5.0, 50.0, 20.0, 0.5
)

R = st.sidebar.slider(
    "Resistência das vias aéreas (R) [cmH₂O·s/L]", 0.0, 30.0, 5.0, 0.5
)

PEEP = st.sidebar.slider(
    "PEEP [cmH₂O]", 0.0, 15.0, 5.0, 0.5
)

A = st.sidebar.slider(
    "Amplitude do Volume [L]", 0.1, 1.0, 0.5, 0.05
)

f = st.sidebar.slider(
    "Frequência Respiratória [Hz]", 0.05, 0.6, 0.25, 0.01
)

st.sidebar.markdown("---")

fistula = st.sidebar.checkbox("Ativar fístula broncopulmonar")

Rf = st.sidebar.slider(
    "Resistência da fístula (Rf) [cmH₂O·s/L]",
    5.0, 200.0, 50.0, 5.0,
    disabled=not fistula
)

V = A * np.sin(2 * np.pi * f * t)
dV = np.gradient(V, dt)

Pel = E * V
Pres = R * dV
P_sem_fistula = Pel + Pres + PEEP

if fistula:
    fator = 1 / (1 + R / Rf)
    P_com_fistula = P_sem_fistula * fator
    Vdot_fistula = P_com_fistula / Rf
else:
    P_com_fistula = P_sem_fistula
    Vdot_fistula = np.zeros_like(t)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Entrada e Fluxos")

    fig1, ax1 = plt.subplots(3, 1, figsize=(6, 7), sharex=True)

    ax1[0].plot(t, V)
    ax1[0].set_ylabel("Volume (L)")
    ax1[0].set_title("Volume de Entrada")

    ax1[1].plot(t, dV, label="Fluxo total")
    if fistula:
        ax1[1].plot(t, dV - Vdot_fistula, "--", label="Fluxo pulmonar")
    ax1[1].set_ylabel("Fluxo (L/s)")
    ax1[1].legend()

    ax1[2].plot(t, Vdot_fistula)
    ax1[2].set_ylabel("Fluxo fístula (L/s)")
    ax1[2].set_xlabel("Tempo (s)")

    st.pyplot(fig1)

with col2:
    st.subheader("Pressão das Vias Aéreas")

    fig2, ax2 = plt.subplots(figsize=(6, 5))

    ax2.plot(t, P_sem_fistula, label="Sem fístula", alpha=0.6)
    if fistula:
        ax2.plot(t, P_com_fistula, label="Com fístula", linewidth=2)

    ax2.set_xlabel("Tempo (s)")
    ax2.set_ylabel("Pressão (cmH₂O)")
    ax2.legend()

    st.pyplot(fig2)

st.subheader("Curva Pressão x Volume")

fig3, ax3 = plt.subplots(figsize=(7, 4))
ax3.plot(V, P_sem_fistula, label="Sem fístula", alpha=0.6)
if fistula:
    ax3.plot(V, P_com_fistula, label="Com fístula")
ax3.set_xlabel("Volume (L)")
ax3.set_ylabel("Pressão (cmH₂O)")
ax3.legend()

st.pyplot(fig3)

