import streamlit as st
import numpy as np
import plotly.graph_objects as go

from simulador import (
    ParametrosSuspensao,
    PerfilPista,
    SimuladorSuspensao
)


# Configuração da página
st.set_page_config(
    page_title="Simulador de Suspensão Automotiva",
    page_icon="🚗",
    layout="wide"
)


# Perfis pré-configurados de veículos reais (modelo 1/4 de veículo, eixo dianteiro)
VEICULOS_REAIS = {
    "Padrão do simulador (Genérico)": {
        "massa_suspensa": 250,
        "massa_roda": 40,
        "rigidez": 15000,
        "amortecimento": 1500,
        "rigidez_pneu": 150000,
        "fonte": "Valores padrão iniciais do simulador."
    },
    "Toyota Camry 2009 (Sedã Médio)": {
        "massa_suspensa": 370,
        "massa_roda": 20,
        "rigidez": 56000,
        "amortecimento": 1150,
        "rigidez_pneu": 175000,
        "fonte": (
            "Frempong et al. (2026), IJERT — 2009 Toyota Camry (eixo dianteiro: "
            "ms = 370 kg, mu = 19,2 kg, ks = 56.044 N/m, cs = 1.147 Ns/m, kt = 173.776 N/m)."
        )
    },
    "BMW 530i (Sedã Executivo)": {
        "massa_suspensa": 345,
        "massa_roda": 48,
        "rigidez": 30000,
        "amortecimento": 1500,
        "rigidez_pneu": 340000,
        "fonte": (
            "van der Sande et al. (2013), Mechatronics — BMW 530i (eixo dianteiro: "
            "ms ≈ 345 kg, mu = 48,3 kg, ks = 30.010 N/m, kt = 310–370 kN/m, "
            "amortecimento linear equivalente = 1.500 Ns/m)."
        )
    }
}

# Perfis de lombadas reais conforme Resolução CONTRAN nº 600/2016
LOMBADAS_REAIS = {
    "Padrão do simulador (0,8 m × 8 cm)": {
        "altura": 8,
        "comprimento": 0.8,
        "velocidade": 5.0,
        "descricao": "Valores padrão iniciais do simulador (18,0 km/h)."
    },
    "CONTRAN Tipo B — Via Local (1,5 m × 8 cm)": {
        "altura": 8,
        "comprimento": 1.5,
        "velocidade": 5.5,
        "descricao": (
            "Resolução CONTRAN nº 600/2016 (Tipo B): comprimento de 1,50 m, "
            "altura entre 6 e 8 cm, velocidade máxima recomendada de 20 km/h (~5,5 m/s)."
        )
    },
    "CONTRAN Tipo A — Via Coletora (3,7 m × 10 cm)": {
        "altura": 10,
        "comprimento": 3.7,
        "velocidade": 8.5,
        "descricao": (
            "Resolução CONTRAN nº 600/2016 (Tipo A): comprimento de 3,70 m, "
            "altura entre 8 e 10 cm, velocidade máxima recomendada de 30 km/h (~8,3 m/s)."
        )
    }
}


def inicializar_estado():
    """Garante valores padrão no Streamlit ao iniciar a sessão."""
    padrao_v = VEICULOS_REAIS["Padrão do simulador (Genérico)"]
    padrao_l = LOMBADAS_REAIS["Padrão do simulador (0,8 m × 8 cm)"]

    defaults = {
        "preset_veiculo": "Padrão do simulador (Genérico)",
        "massa_suspensa": padrao_v["massa_suspensa"],
        "massa_roda": padrao_v["massa_roda"],
        "rigidez": padrao_v["rigidez"],
        "amortecimento": padrao_v["amortecimento"],
        "rigidez_pneu": padrao_v["rigidez_pneu"],
        "preset_lombada": "Padrão do simulador (0,8 m × 8 cm)",
        "altura": padrao_l["altura"],
        "comprimento": padrao_l["comprimento"],
        "velocidade": padrao_l["velocidade"],
    }

    for chave, valor in defaults.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


def aplicar_preset_veiculo():
    escolha = st.session_state["preset_veiculo"]
    dados = VEICULOS_REAIS[escolha]
    st.session_state["massa_suspensa"] = dados["massa_suspensa"]
    st.session_state["massa_roda"] = dados["massa_roda"]
    st.session_state["rigidez"] = dados["rigidez"]
    st.session_state["amortecimento"] = dados["amortecimento"]
    st.session_state["rigidez_pneu"] = dados["rigidez_pneu"]


def aplicar_preset_lombada():
    escolha = st.session_state["preset_lombada"]
    dados = LOMBADAS_REAIS[escolha]
    st.session_state["altura"] = dados["altura"]
    st.session_state["comprimento"] = dados["comprimento"]
    st.session_state["velocidade"] = dados["velocidade"]


def executar_modelo(
    massa_suspensa,
    massa_roda,
    rigidez,
    amortecimento,
    rigidez_pneu,
    altura,
    comprimento,
    velocidade,
    tempo_final=None
):
    """Executa uma simulação e retorna os resultados principais."""
    parametros = ParametrosSuspensao(
        massa_suspensa,
        massa_roda,
        rigidez,
        amortecimento,
        rigidez_pneu
    )

    pista = PerfilPista(
        altura / 100,
        comprimento,
        velocidade
    )

    simulador = SimuladorSuspensao(parametros, pista)
    simulador.simular(tempo_final=tempo_final)

    aceleracao_maxima = float(np.max(np.abs(simulador.aceleracao_carro)))
    deslocamento_maximo = float(np.max(np.abs(simulador.posicao_carro)))
    aceleracao_rms = float(np.sqrt(np.mean(simulador.aceleracao_carro ** 2)))

    return simulador, pista, {
        "Aceleração máxima (m/s²)": aceleracao_maxima,
        "Deslocamento máximo (cm)": deslocamento_maximo * 100,
        "Aceleração RMS (m/s²)": aceleracao_rms
    }


inicializar_estado()

# Título
st.title("🚗 Simulador de Suspensão Automotiva")

st.write(
    "Explore como diferentes parâmetros da suspensão influenciam o comportamento "
    "de um veículo ao passar por uma lombada, utilizando exemplos de veículos reais "
    "e dimensões normatizadas pelo CONTRAN."
)

# Painel lateral
st.sidebar.header("Exemplos de veículos reais")
st.sidebar.selectbox(
    "Carregar parâmetros de veículo",
    options=list(VEICULOS_REAIS.keys()),
    key="preset_veiculo",
    on_change=aplicar_preset_veiculo
)
st.sidebar.caption(VEICULOS_REAIS[st.session_state["preset_veiculo"]]["fonte"])

st.sidebar.header("Parâmetros do veículo")

massa_suspensa = st.sidebar.slider(
    "Massa suspensa (kg)",
    150, 450, key="massa_suspensa", step=5
)

massa_roda = st.sidebar.slider(
    "Massa da roda (kg)",
    15, 80, key="massa_roda", step=1
)

rigidez = st.sidebar.slider(
    "Rigidez da suspensão (N/m)",
    5000, 65000, key="rigidez", step=500
)

amortecimento = st.sidebar.slider(
    "Amortecimento (Ns/m)",
    300, 4000, key="amortecimento", step=50
)

rigidez_pneu = st.sidebar.slider(
    "Rigidez do pneu (N/m)",
    80000, 380000, key="rigidez_pneu", step=5000
)

st.sidebar.header("Dados da lombada (CONTRAN 600/2016)")
st.sidebar.selectbox(
    "Carregar modelo de lombada",
    options=list(LOMBADAS_REAIS.keys()),
    key="preset_lombada",
    on_change=aplicar_preset_lombada
)
st.sidebar.caption(LOMBADAS_REAIS[st.session_state["preset_lombada"]]["descricao"])

st.sidebar.header("Parâmetros da pista")

altura = st.sidebar.slider(
    "Altura da lombada (cm)",
    2, 15, key="altura", step=1
)

comprimento = st.sidebar.slider(
    "Comprimento da lombada (m)",
    0.3, 4.5, key="comprimento", step=0.1
)

velocidade = st.sidebar.slider(
    "Velocidade do veículo (m/s)",
    1.0, 15.0, key="velocidade", step=0.5
)
st.sidebar.caption(f"Velocidade equivalente: {velocidade * 3.6:.1f} km/h")


aba_individual, aba_comparacao = st.tabs([
    "Simulação Individual e Sensibilidade",
    "Comparação entre Dois Veículos"
])


with aba_individual:
    executar = st.button(
        "Executar simulação",
        type="primary",
        key="btn_individual"
    )

    if executar:
        with st.spinner("Calculando as simulações..."):
            try:
                simulador, pista, resultados_principais = executar_modelo(
                    massa_suspensa,
                    massa_roda,
                    rigidez,
                    amortecimento,
                    rigidez_pneu,
                    altura,
                    comprimento,
                    velocidade
                )

                st.success("Simulação concluída!")

                # Resultados da simulação principal
                st.subheader("Resultados da simulação principal")

                coluna1, coluna2, coluna3 = st.columns(3)

                coluna1.metric(
                    "Aceleração máxima",
                    f"{resultados_principais['Aceleração máxima (m/s²)']:.3f} m/s²"
                )

                coluna2.metric(
                    "Deslocamento máximo",
                    f"{resultados_principais['Deslocamento máximo (cm)']:.3f} cm"
                )

                coluna3.metric(
                    "Aceleração RMS",
                    f"{resultados_principais['Aceleração RMS (m/s²)']:.3f} m/s²"
                )

                # Gráfico 1: pista e roda (Plotly)
                st.subheader("1. Movimento da roda")

                deslocamento_pista = [
                    pista.deslocamento(t) * 100
                    for t in simulador.tempos
                ]

                fig1 = go.Figure()
                fig1.add_trace(go.Scatter(
                    x=simulador.tempos,
                    y=deslocamento_pista,
                    mode="lines",
                    name="Pista (Lombada)",
                    line=dict(dash="dash", width=2)
                ))
                fig1.add_trace(go.Scatter(
                    x=simulador.tempos,
                    y=simulador.posicao_roda * 100,
                    mode="lines",
                    name="Roda",
                    line=dict(width=2.5)
                ))
                fig1.update_layout(
                    xaxis_title="Tempo (s)",
                    yaxis_title="Deslocamento (cm)",
                    hovermode="x unified",
                    height=380,
                    margin=dict(t=20, b=40)
                )
                st.plotly_chart(fig1, use_container_width=True)

                # Gráfico 2: carroceria (Plotly)
                st.subheader("2. Movimento da carroceria")

                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=simulador.tempos,
                    y=simulador.posicao_carro * 100,
                    mode="lines",
                    name="Carroceria",
                    line=dict(width=2.5)
                ))
                fig2.update_layout(
                    xaxis_title="Tempo (s)",
                    yaxis_title="Deslocamento (cm)",
                    hovermode="x unified",
                    height=380,
                    margin=dict(t=20, b=40)
                )
                st.plotly_chart(fig2, use_container_width=True)

                # Gráfico 3: aceleração (Plotly)
                st.subheader("3. Aceleração da carroceria")

                fig3 = go.Figure()
                fig3.add_trace(go.Scatter(
                    x=simulador.tempos,
                    y=simulador.aceleracao_carro,
                    mode="lines",
                    name="Aceleração da carroceria",
                    line=dict(width=2.5)
                ))
                fig3.update_layout(
                    xaxis_title="Tempo (s)",
                    yaxis_title="Aceleração (m/s²)",
                    hovermode="x unified",
                    height=380,
                    margin=dict(t=20, b=40)
                )
                st.plotly_chart(fig3, use_container_width=True)

                # Comparação de amortecimento
                st.header("4. Comparação entre diferentes amortecimentos")
                st.write(
                    "Nesta análise, o amortecimento é alterado enquanto os "
                    "demais parâmetros permanecem iguais aos escolhidos na barra lateral."
                )

                valores_amortecimento = [500, 1500, 3000]
                resultados_amortecimento = []

                for valor in valores_amortecimento:
                    _, _, metricas = executar_modelo(
                        massa_suspensa,
                        massa_roda,
                        rigidez,
                        valor,
                        rigidez_pneu,
                        altura,
                        comprimento,
                        velocidade
                    )

                    resultados_amortecimento.append({
                        "Amortecimento (Ns/m)": valor,
                        **metricas
                    })

                st.table(resultados_amortecimento)

                fig4 = go.Figure()
                fig4.add_trace(go.Scatter(
                    x=valores_amortecimento,
                    y=[r["Aceleração RMS (m/s²)"] for r in resultados_amortecimento],
                    mode="lines+markers",
                    name="Aceleração RMS",
                    marker=dict(size=9),
                    line=dict(width=2.5)
                ))
                fig4.update_layout(
                    title="Aceleração RMS para diferentes amortecimentos",
                    xaxis_title="Amortecimento (Ns/m)",
                    yaxis_title="Aceleração RMS (m/s²)",
                    hovermode="x unified",
                    height=380
                )
                st.plotly_chart(fig4, use_container_width=True)

                # Comparação de rigidez
                st.header("5. Comparação entre diferentes rigidezes")
                st.write(
                    "Nesta análise, a rigidez da suspensão é alterada enquanto "
                    "os demais parâmetros permanecem iguais aos escolhidos na barra lateral."
                )

                valores_rigidez = [10000, 15000, 20000]
                resultados_rigidez = []

                for valor in valores_rigidez:
                    _, _, metricas = executar_modelo(
                        massa_suspensa,
                        massa_roda,
                        valor,
                        amortecimento,
                        rigidez_pneu,
                        altura,
                        comprimento,
                        velocidade
                    )

                    resultados_rigidez.append({
                        "Rigidez (N/m)": valor,
                        **metricas
                    })

                st.table(resultados_rigidez)

                fig5 = go.Figure()
                fig5.add_trace(go.Scatter(
                    x=valores_rigidez,
                    y=[r["Aceleração RMS (m/s²)"] for r in resultados_rigidez],
                    mode="lines+markers",
                    name="Aceleração RMS",
                    marker=dict(size=9),
                    line=dict(width=2.5)
                ))
                fig5.update_layout(
                    title="Aceleração RMS para diferentes rigidezes",
                    xaxis_title="Rigidez da suspensão (N/m)",
                    yaxis_title="Aceleração RMS (m/s²)",
                    hovermode="x unified",
                    height=380
                )
                st.plotly_chart(fig5, use_container_width=True)

                st.caption(
                    "Observação: a aceleração RMS é um indicador numérico usado "
                    "neste projeto para comparar as simulações. Ela não representa, "
                    "por si só, uma avaliação completa do conforto ou da segurança "
                    "de um veículo real."
                )

            except Exception as erro:
                st.error(f"Erro durante a simulação: {erro}")

    else:
        st.info(
            "Altere os parâmetros na barra lateral (ou carregue um veículo real e "
            "uma lombada do CONTRAN) e clique em 'Executar simulação' para "
            "visualizar os resultados."
        )


with aba_comparacao:
    st.subheader("Comparação direta entre dois veículos na mesma lombada")
    st.write(
        f"Lombada ativa (barra lateral): **altura = {altura} cm**, "
        f"**comprimento = {comprimento:.1f} m**, "
        f"**velocidade = {velocidade:.1f} m/s ({velocidade * 3.6:.1f} km/h)**."
    )

    opcoes_comp = list(VEICULOS_REAIS.keys()) + ["Personalizado (barra lateral)"]

    col_sel1, col_sel2 = st.columns(2)
    with col_sel1:
        veiculo_a = st.selectbox(
            "Veículo A",
            options=opcoes_comp,
            index=1,  # Toyota Camry 2009 por padrão
            key="comp_veiculo_a"
        )
    with col_sel2:
        veiculo_b = st.selectbox(
            "Veículo B",
            options=opcoes_comp,
            index=2,  # BMW 530i por padrão
            key="comp_veiculo_b"
        )

    def obter_params(nome):
        if nome == "Personalizado (barra lateral)":
            return {
                "massa_suspensa": massa_suspensa,
                "massa_roda": massa_roda,
                "rigidez": rigidez,
                "amortecimento": amortecimento,
                "rigidez_pneu": rigidez_pneu,
            }
        return VEICULOS_REAIS[nome]

    params_a = obter_params(veiculo_a)
    params_b = obter_params(veiculo_b)

    comparar = st.button(
        "Comparar veículos",
        type="primary",
        key="btn_comparar"
    )

    if comparar:
        with st.spinner("Simulando os dois veículos..."):
            try:
                tempo_comum = max(3.0, (comprimento / velocidade) + 2.5)

                sim_a, pista_comp, met_a = executar_modelo(
                    params_a["massa_suspensa"],
                    params_a["massa_roda"],
                    params_a["rigidez"],
                    params_a["amortecimento"],
                    params_a["rigidez_pneu"],
                    altura,
                    comprimento,
                    velocidade,
                    tempo_final=tempo_comum
                )

                sim_b, _, met_b = executar_modelo(
                    params_b["massa_suspensa"],
                    params_b["massa_roda"],
                    params_b["rigidez"],
                    params_b["amortecimento"],
                    params_b["rigidez_pneu"],
                    altura,
                    comprimento,
                    velocidade,
                    tempo_final=tempo_comum
                )

                st.success("Comparação concluída!")

                # Tabela comparativa de parâmetros e métricas
                tabela_comp = [
                    {
                        "Veículo": veiculo_a,
                        "Massa suspensa (kg)": params_a["massa_suspensa"],
                        "Massa roda (kg)": params_a["massa_roda"],
                        "Rigidez susp. (N/m)": params_a["rigidez"],
                        "Amortecimento (Ns/m)": params_a["amortecimento"],
                        "Rigidez pneu (N/m)": params_a["rigidez_pneu"],
                        "Acel. máx. (m/s²)": round(met_a["Aceleração máxima (m/s²)"], 3),
                        "Desloc. máx. (cm)": round(met_a["Deslocamento máximo (cm)"], 3),
                        "Acel. RMS (m/s²)": round(met_a["Aceleração RMS (m/s²)"], 3),
                    },
                    {
                        "Veículo": veiculo_b,
                        "Massa suspensa (kg)": params_b["massa_suspensa"],
                        "Massa roda (kg)": params_b["massa_roda"],
                        "Rigidez susp. (N/m)": params_b["rigidez"],
                        "Amortecimento (Ns/m)": params_b["amortecimento"],
                        "Rigidez pneu (N/m)": params_b["rigidez_pneu"],
                        "Acel. máx. (m/s²)": round(met_b["Aceleração máxima (m/s²)"], 3),
                        "Desloc. máx. (cm)": round(met_b["Deslocamento máximo (cm)"], 3),
                        "Acel. RMS (m/s²)": round(met_b["Aceleração RMS (m/s²)"], 3),
                    }
                ]
                st.table(tabela_comp)

                # Gráfico comparativo 1: Deslocamento da carroceria
                st.subheader("1. Deslocamento da carroceria (Veículo A vs. Veículo B)")
                fig_comp_carro = go.Figure()
                fig_comp_carro.add_trace(go.Scatter(
                    x=sim_a.tempos,
                    y=sim_a.posicao_carro * 100,
                    mode="lines",
                    name=veiculo_a,
                    line=dict(width=2.5)
                ))
                fig_comp_carro.add_trace(go.Scatter(
                    x=sim_b.tempos,
                    y=sim_b.posicao_carro * 100,
                    mode="lines",
                    name=veiculo_b,
                    line=dict(width=2.5)
                ))
                fig_comp_carro.update_layout(
                    xaxis_title="Tempo (s)",
                    yaxis_title="Deslocamento da carroceria (cm)",
                    hovermode="x unified",
                    height=400
                )
                st.plotly_chart(fig_comp_carro, use_container_width=True)

                # Gráfico comparativo 2: Movimento da roda vs pista
                st.subheader("2. Movimento da roda vs. Perfil da pista")
                deslocamento_pista_comp = [
                    pista_comp.deslocamento(t) * 100
                    for t in sim_a.tempos
                ]
                fig_comp_roda = go.Figure()
                fig_comp_roda.add_trace(go.Scatter(
                    x=sim_a.tempos,
                    y=deslocamento_pista_comp,
                    mode="lines",
                    name="Pista (Lombada)",
                    line=dict(dash="dash", width=2)
                ))
                fig_comp_roda.add_trace(go.Scatter(
                    x=sim_a.tempos,
                    y=sim_a.posicao_roda * 100,
                    mode="lines",
                    name=f"Roda — {veiculo_a}",
                    line=dict(width=2.5)
                ))
                fig_comp_roda.add_trace(go.Scatter(
                    x=sim_b.tempos,
                    y=sim_b.posicao_roda * 100,
                    mode="lines",
                    name=f"Roda — {veiculo_b}",
                    line=dict(width=2.5)
                ))
                fig_comp_roda.update_layout(
                    xaxis_title="Tempo (s)",
                    yaxis_title="Deslocamento (cm)",
                    hovermode="x unified",
                    height=400
                )
                st.plotly_chart(fig_comp_roda, use_container_width=True)

                # Gráfico comparativo 3: Aceleração da carroceria
                st.subheader("3. Aceleração da carroceria (Veículo A vs. Veículo B)")
                fig_comp_acel = go.Figure()
                fig_comp_acel.add_trace(go.Scatter(
                    x=sim_a.tempos,
                    y=sim_a.aceleracao_carro,
                    mode="lines",
                    name=veiculo_a,
                    line=dict(width=2.5)
                ))
                fig_comp_acel.add_trace(go.Scatter(
                    x=sim_b.tempos,
                    y=sim_b.aceleracao_carro,
                    mode="lines",
                    name=veiculo_b,
                    line=dict(width=2.5)
                ))
                fig_comp_acel.update_layout(
                    xaxis_title="Tempo (s)",
                    yaxis_title="Aceleração (m/s²)",
                    hovermode="x unified",
                    height=400
                )
                st.plotly_chart(fig_comp_acel, use_container_width=True)

            except Exception as erro:
                st.error(f"Erro durante a comparação: {erro}")
    else:
        st.info(
            "Selecione dois veículos acima e clique em 'Comparar veículos' para "
            "sobrepor os gráficos e comparar as métricas de conforto e deslocamento."
        )
