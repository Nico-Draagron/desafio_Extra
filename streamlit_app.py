# -*- coding: utf-8 -*-
"""Aplicação Streamlit para o Agente Conversacional de Análise de CSV"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import io
import base64
import json
import warnings
warnings.filterwarnings('ignore')

# ===========================
# NOVOS IMPORTS - INTEGRAÇÃO COM AGENT
# ===========================
from agent.agent_core import create_agent
from utils.csv_handler import load_and_validate_csv
from utils.plot_handler import get_saved_plots

# Imports para relatório PDF (mantidos do original)
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️ ReportLab não está instalado. Exportação PDF desabilitada.")

# ===========================
# CONFIGURAÇÃO DA PÁGINA
# ===========================

st.set_page_config(
    page_title="Agente Conversacional – Análise de CSV",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===========================
# ESTILOS CSS (mantidos do original)
# ===========================

st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
        border-bottom: 3px solid #1f77b4;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .agent-message {
        background-color: #f0f4f8;
        border-left: 4px solid #4caf50;
    }
    .intent-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 8px;
        border: 2px dashed #ff9800;
        margin: 1rem 0;
        font-family: monospace;
    }
    .error-box {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #f44336;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #e8f5e9;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4caf50;
        margin: 1rem 0;
    }
    .thinking-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ff9800;
        margin: 1rem 0;
        font-family: monospace;
        font-size: 0.9rem;
    }
    .footer {
        text-align: center;
        padding: 2rem 0;
        color: #7f8c8d;
        border-top: 1px solid #ecf0f1;
        margin-top: 3rem;
    }
    </style>
""", unsafe_allow_html=True)

# ===========================
# INICIALIZAÇÃO DO SESSION STATE
# ===========================

if 'df' not in st.session_state:
    st.session_state.df = None
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'memory' not in st.session_state:
    st.session_state.memory = []
if 'analises_realizadas' not in st.session_state:
    st.session_state.analises_realizadas = []
if 'conclusoes' not in st.session_state:
    st.session_state.conclusoes = []
if 'show_reasoning' not in st.session_state:
    st.session_state.show_reasoning = False

# ===========================
# FUNÇÕES DE ANÁLISE (mantidas do original para compatibilidade)
# ===========================

def identificar_tipos_dados(df):
    """Identifica e classifica os tipos de dados do dataframe"""
    tipos = {
        'numericas': [],
        'categoricas': [],
        'datetime': [],
        'booleanas': []
    }
    
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            tipos['numericas'].append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            tipos['datetime'].append(col)
        elif pd.api.types.is_bool_dtype(df[col]):
            tipos['booleanas'].append(col)
        else:
            try:
                pd.to_datetime(df[col], errors='raise')
                tipos['datetime'].append(col)
            except:
                tipos['categoricas'].append(col)
    
    return tipos

def calcular_estatisticas(df, colunas_numericas):
    """Calcula estatísticas descritivas para colunas numéricas"""
    estatisticas = {}
    for col in colunas_numericas:
        if col in df.columns:
            estatisticas[col] = {
                'Média': df[col].mean(),
                'Mediana': df[col].median(),
                'Desvio Padrão': df[col].std(),
                'Mínimo': df[col].min(),
                'Máximo': df[col].max(),
                'Q1': df[col].quantile(0.25),
                'Q3': df[col].quantile(0.75),
                'IQR': df[col].quantile(0.75) - df[col].quantile(0.25),
                'Variância': df[col].var(),
                'Coef. Variação': (df[col].std() / df[col].mean() * 100) if df[col].mean() != 0 else 0
            }
    return estatisticas

# ===========================
# NOVA FUNÇÃO process_user_question - INTEGRADA COM AGENT
# ===========================

def process_user_question(question: str):
    """Processa a pergunta do usuário com o agente autônomo"""
    
    # Adicionar pergunta ao histórico
    st.session_state.chat_history.append({
        "role": "user",
        "content": question,
        "timestamp": datetime.now()
    })
    
    if st.session_state.agent is None:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": "Por favor, carregue um arquivo CSV primeiro.",
            "type": "error"
        })
        return
    
    # AGENTE EXECUTA AUTOMATICAMENTE - SEM CONFIRMAÇÃO
    with st.spinner("🤔 Analisando com inteligência artificial..."):
        try:
            resultado = st.session_state.agent.ask(question)
            
            if resultado["success"]:
                # Adicionar resposta bem-sucedida
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": resultado["answer"],
                    "timestamp": datetime.now(),
                    "intermediate_steps": resultado.get("intermediate_steps", [])
                })
                
                # Adicionar à memória de análises
                st.session_state.memory.append({
                    "timestamp": datetime.now(),
                    "question": question,
                    "result": "success",
                    "answer_preview": resultado["answer"][:100] + "..."
                })
            else:
                # Adicionar erro ao histórico
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": f"❌ Erro: {resultado['error']}",
                    "type": "error",
                    "timestamp": datetime.now()
                })
                
                st.session_state.memory.append({
                    "timestamp": datetime.now(),
                    "question": question,
                    "result": "error",
                    "error": resultado['error']
                })
                
        except Exception as e:
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": f"❌ Erro inesperado: {str(e)}",
                "type": "error",
                "timestamp": datetime.now()
            })
    
    # Limitar tamanho da memória
    if len(st.session_state.memory) > 50:
        st.session_state.memory = st.session_state.memory[-50:]

# ===========================
# FUNÇÕES DE INTERFACE
# ===========================

def render_chat_message(msg):
    """Renderiza uma mensagem do chat"""
    if msg["role"] == "user":
        st.markdown(
            f'<div class="chat-message user-message">'
            f'👤 <b>Você:</b> {msg["content"]}'
            f'</div>', 
            unsafe_allow_html=True
        )
    else:
        if msg.get("type") == "error":
            st.markdown(
                f'<div class="error-box">❌ {msg["content"]}</div>', 
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="chat-message agent-message">'
                f'🤖 <b>Agente:</b> {msg["content"]}'
                f'</div>', 
                unsafe_allow_html=True
            )
            
            # Mostrar raciocínio intermediário se habilitado
            if st.session_state.show_reasoning and "intermediate_steps" in msg:
                with st.expander("🧠 Ver Raciocínio do Agente", expanded=False):
                    for i, (action, observation) in enumerate(msg["intermediate_steps"], 1):
                        st.markdown(f"**Passo {i}:**")
                        st.markdown(f"- **Ação:** `{action.tool}` com input: `{action.tool_input}`")
                        st.markdown(f"- **Observação:** {observation}")
                        st.divider()

def display_generated_plots():
    """Exibe gráficos gerados pelo agente"""
    plots = get_saved_plots()
    
    if plots:
        st.divider()
        st.subheader("📊 Gráficos Gerados")
        
        # Exibir em colunas
        cols = st.columns(2)
        for idx, plot_path in enumerate(plots):
            with cols[idx % 2]:
                st.image(plot_path, use_container_width=True)
                
                # Botão para download
                with open(plot_path, "rb") as f:
                    st.download_button(
                        label=f"📥 Download {plot_path.split('/')[-1]}",
                        data=f,
                        file_name=plot_path.split('/')[-1],
                        mime="image/png",
                        key=f"download_{idx}_{datetime.now().timestamp()}"
                    )

def render_chat_interface():
    """Renderiza a interface de chat conversacional"""
    st.markdown("### 💬 Chat Conversacional")
    
    # Container para histórico
    chat_container = st.container()
    
    with chat_container:
        # Mostrar histórico de chat (últimas 20 mensagens)
        for msg in st.session_state.chat_history[-20:]:
            render_chat_message(msg)
    
    # Exibir gráficos gerados
    display_generated_plots()
    
    st.divider()
    
    # Input de chat
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_input = st.text_input(
            "Digite sua pergunta:",
            placeholder="Ex: Mostre um histograma da coluna Amount",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("🚀 Enviar", type="primary", use_container_width=True)
    
    # Processar input
    if send_button and user_input:
        process_user_question(user_input)
        st.rerun()

# ===========================
# FUNÇÕES PARA EXPORTAÇÃO DE RELATÓRIOS
# ===========================

def export_conversation_history():
    """Exporta o histórico de conversa"""
    if st.session_state.agent:
        return st.session_state.agent.get_conversation_history()
    else:
        history = "=== HISTÓRICO DE CONVERSA ===\n\n"
        for msg in st.session_state.chat_history:
            timestamp = msg.get("timestamp", datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
            role = "Usuário" if msg["role"] == "user" else "Agente"
            content = msg["content"]
            history += f"[{timestamp}] {role}: {content}\n\n"
        return history

def generate_pdf_report():
    """Gera relatório PDF com as análises realizadas"""
    if not PDF_AVAILABLE:
        return None
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []
    
    # Título
    elements.append(Paragraph("Relatório de Análise de Dados", styles['Title']))
    elements.append(Spacer(1, 20))
    
    # Data do relatório
    elements.append(Paragraph(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Informações do dataset
    if st.session_state.df is not None:
        elements.append(Paragraph("Informações do Dataset", styles['Heading2']))
        info_data = [
            ["Métrica", "Valor"],
            ["Total de linhas", f"{st.session_state.df.shape[0]:,}"],
            ["Total de colunas", f"{st.session_state.df.shape[1]}"],
            ["Valores faltantes", f"{st.session_state.df.isnull().sum().sum():,}"],
            ["Memória (MB)", f"{st.session_state.df.memory_usage(deep=True).sum() / 1024**2:.2f}"]
        ]
        
        table = Table(info_data, hAlign='LEFT')
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 12),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 20))
    
    # Análises realizadas
    if st.session_state.memory:
        elements.append(Paragraph("Análises Realizadas", styles['Heading2']))
        for mem in st.session_state.memory[-10:]:
            timestamp = mem["timestamp"].strftime("%H:%M:%S")
            question = mem["question"]
            result = "✅ Sucesso" if mem["result"] == "success" else "❌ Erro"
            elements.append(Paragraph(f"• [{timestamp}] {question} - {result}", styles['Normal']))
        elements.append(Spacer(1, 20))
    
    # Conclusões
    if st.session_state.conclusoes:
        elements.append(Paragraph("Conclusões", styles['Heading2']))
        for conclusao in st.session_state.conclusoes:
            elements.append(Paragraph(f"• {conclusao}", styles['Normal']))
    
    doc.build(elements)
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data

# ===========================
# INTERFACE PRINCIPAL
# ===========================

st.markdown('<h1 class="main-header">🤖 Agente Conversacional – Análise de CSV</h1>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Configurações")
    
    # Upload do arquivo
    uploaded_file = st.file_uploader(
        "📁 Carregar arquivo CSV",
        type=['csv'],
        help="Selecione um arquivo CSV para análise"
    )
    
    if uploaded_file is not None:
        # Usar a nova função de validação
        df_loaded, validation = load_and_validate_csv(uploaded_file)
        
        if df_loaded is not None:
            st.session_state.df = df_loaded
            
            # Mostrar validação
            if validation["is_valid"]:
                st.success(f"✅ CSV carregado: {df_loaded.shape[0]:,} linhas x {df_loaded.shape[1]} colunas")
            
            if validation["warnings"]:
                for warning in validation["warnings"]:
                    st.warning(f"⚠️ {warning}")
            
            # Criar agente automaticamente após upload bem-sucedido
            if st.session_state.agent is None:
                with st.spinner("🤖 Inicializando agente inteligente..."):
                    st.session_state.agent = create_agent(
                        df_loaded, 
                        verbose=st.session_state.show_reasoning
                    )
                st.success("✅ Agente criado com sucesso!")
            
            # Preview dos dados
            with st.expander("👀 Visualizar Dados"):
                st.dataframe(df_loaded.head(10))
            
            # Informações do dataset
            with st.expander("📊 Informações"):
                tipos = identificar_tipos_dados(df_loaded)
                st.write(f"**Colunas numéricas ({len(tipos['numericas'])}):**")
                if tipos['numericas']:
                    st.write(", ".join(tipos['numericas'][:10]))
                st.write(f"**Colunas categóricas ({len(tipos['categoricas'])}):**")
                if tipos['categoricas']:
                    st.write(", ".join(tipos['categoricas'][:10]))
        else:
            # Mostrar erros de validação
            for error in validation["errors"]:
                st.error(f"❌ {error}")
    
    st.divider()
    
    # Configurações do agente
    st.subheader("🤖 Configurações do Agente")
    
    show_reasoning = st.checkbox(
        "Mostrar raciocínio do agente",
        value=st.session_state.show_reasoning,
        help="Exibe os passos intermediários de raciocínio do agente"
    )
    st.session_state.show_reasoning = show_reasoning
    
    # Recrear agente se mudou a configuração de verbose
    if st.session_state.agent and st.session_state.df is not None:
        if st.button("🔄 Recriar Agente", use_container_width=True):
            with st.spinner("🤖 Recriando agente..."):
                st.session_state.agent = create_agent(
                    st.session_state.df, 
                    verbose=st.session_state.show_reasoning
                )
            st.success("✅ Agente recriado!")
    
    st.divider()
    
    # Estatísticas da sessão
    if st.session_state.agent:
        st.subheader("📊 Estatísticas da Sessão")
        stats = st.session_state.agent.get_statistics()
        st.metric("Perguntas Feitas", stats['user_questions'])
        st.metric("Total de Mensagens", stats['total_messages'])
        st.metric("Análises Realizadas", len(st.session_state.memory))
        
        # Botões de ação
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Nova Conversa", use_container_width=True):
                st.session_state.agent.reset()
                st.session_state.chat_history = []
                st.session_state.memory = []
                st.rerun()
        
        with col2:
            if st.button("🗑️ Limpar Gráficos", use_container_width=True):
                # Limpar gráficos salvos
                import os
                plots_dir = "generated_plots"
                if os.path.exists(plots_dir):
                    for file in os.listdir(plots_dir):
                        if file.endswith('.png'):
                            os.remove(os.path.join(plots_dir, file))
                st.success("✅ Gráficos limpos!")
                st.rerun()

# Área principal
if st.session_state.df is not None and st.session_state.agent is not None:
    # Tabs
    tab_chat, tab_preview, tab_logs, tab_examples = st.tabs([
        "💬 Chat", "👁️ Visualização", "📜 Logs", "📚 Exemplos"
    ])
    
    with tab_chat:
        render_chat_interface()
    
    with tab_preview:
        st.markdown("### 📊 Visualização do Dataset")
        
        df = st.session_state.df
        
        # Informações básicas
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Linhas", f"{df.shape[0]:,}")
        with col2:
            st.metric("Colunas", df.shape[1])
        with col3:
            st.metric("Valores Nulos", f"{df.isnull().sum().sum():,}")
        with col4:
            st.metric("Memória (MB)", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f}")
        
        st.divider()
        
        # Amostra dos dados
        st.markdown("#### Amostra dos Dados")
        st.dataframe(df.head(20), use_container_width=True)
        
        st.divider()
        
        # Estatísticas descritivas
        st.markdown("#### Estatísticas Descritivas")
        st.dataframe(df.describe(), use_container_width=True)
        
        # Tipos de dados
        tipos = identificar_tipos_dados(df)
        st.markdown("#### Tipos de Colunas")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Numéricas ({len(tipos['numericas'])}):**")
            if tipos['numericas']:
                st.write(", ".join(tipos['numericas'][:10]))
                if len(tipos['numericas']) > 10:
                    st.write(f"... e mais {len(tipos['numericas']) - 10} colunas")
        
        with col2:
            st.markdown(f"**Categóricas ({len(tipos['categoricas'])}):**")
            if tipos['categoricas']:
                st.write(", ".join(tipos['categoricas'][:10]))
                if len(tipos['categoricas']) > 10:
                    st.write(f"... e mais {len(tipos['categoricas']) - 10} colunas")
    
    with tab_logs:
        st.markdown("### 📜 Histórico de Ações")
        
        if st.session_state.memory:
            # Criar DataFrame do log
            log_data = []
            for mem in st.session_state.memory[-20:]:  # Últimas 20 ações
                log_data.append({
                    "Timestamp": mem["timestamp"].strftime("%H:%M:%S"),
                    "Pergunta": mem["question"][:50] + "..." if len(mem["question"]) > 50 else mem["question"],
                    "Status": "✅" if mem["result"] == "success" else "❌"
                })
            
            log_df = pd.DataFrame(log_data)
            st.dataframe(log_df, use_container_width=True)
            
            # Estatísticas
            st.markdown("#### 📊 Estatísticas")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                success_count = sum(1 for m in st.session_state.memory if m["result"] == "success")
                st.metric("Sucessos", success_count)
            
            with col2:
                error_count = sum(1 for m in st.session_state.memory if m["result"] == "error")
                st.metric("Erros", error_count)
            
            with col3:
                if st.session_state.memory:
                    success_rate = (success_count / len(st.session_state.memory)) * 100
                    st.metric("Taxa de Sucesso", f"{success_rate:.1f}%")
            
            # Exportar histórico
            st.divider()
            col1, col2 = st.columns(2)
            
            with col1:
                history_text = export_conversation_history()
                if st.download_button(
                    label="📥 Exportar Histórico (TXT)",
                    data=history_text,
                    file_name=f"historico_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                ):
                    st.success("✅ Histórico exportado!")
            
            with col2:
                if PDF_AVAILABLE:
                    pdf_data = generate_pdf_report()
                    if pdf_data and st.download_button(
                        label="📥 Exportar Relatório (PDF)",
                        data=pdf_data,
                        file_name=f"relatorio_analise_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    ):
                        st.success("✅ Relatório PDF exportado!")
                else:
                    st.info("📄 Instale reportlab para exportar PDF")
        else:
            st.info("Nenhuma ação registrada ainda.")
    
    with tab_examples:
        st.markdown("### 📚 Exemplos de Perguntas")
        
        st.markdown("""
        O agente inteligente pode responder a perguntas em linguagem natural sobre seus dados.
        Aqui estão alguns exemplos do que você pode perguntar:
        
        **📊 Descrição dos Dados:**
        - "Descreva as características principais deste dataset"
        - "Quais são os tipos de dados de cada coluna?"
        - "Quantos valores faltantes existem?"
        - "Mostre um resumo estatístico das colunas numéricas"
        
        **📈 Análise Estatística:**
        - "Calcule as estatísticas descritivas das colunas numéricas"
        - "Qual a média, mediana e desvio padrão da coluna Amount?"
        - "Quais colunas têm maior variabilidade?"
        - "Compare as distribuições das variáveis V1 e V2"
        
        **📉 Visualizações:**
        - "Crie um histograma da coluna Amount"
        - "Mostre um scatter plot entre V1 e V2"
        - "Gere uma matriz de correlação das variáveis numéricas"
        - "Faça um boxplot para detectar outliers"
        
        **🔍 Detecção de Anomalias:**
        - "Existem outliers na coluna Amount?"
        - "Detecte valores atípicos usando o método IQR"
        - "Quais transações são outliers?"
        - "Identifique padrões anômalos nos dados"
        
        **💡 Conclusões e Insights:**
        - "Quais são suas principais conclusões sobre estes dados?"
        - "Resuma os insights mais importantes"
        - "Com base nas análises, o que você descobriu?"
        - "Gere um relatório executivo dos achados"
        """)
        
        # Botões de teste rápido
        st.divider()
        st.markdown("#### 🚀 Testes Rápidos")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Descrever Dataset", use_container_width=True):
                process_user_question("Descreva as características principais deste dataset")
                st.rerun()
            
            if st.button("📈 Estatísticas", use_container_width=True):
                process_user_question("Calcule as estatísticas descritivas das principais colunas numéricas")
                st.rerun()
        
        with col2:
            if st.button("📉 Criar Histograma", use_container_width=True):
                process_user_question("Crie um histograma da primeira coluna numérica")
                st.rerun()
            
            if st.button("🔍 Detectar Outliers", use_container_width=True):
                process_user_question("Detecte outliers nas colunas numéricas principais")
                st.rerun()
        
        with col3:
            if st.button("📊 Correlação", use_container_width=True):
                process_user_question("Mostre a matriz de correlação das variáveis numéricas")
                st.rerun()
            
            if st.button("💡 Conclusões", use_container_width=True):
                process_user_question("Quais são suas principais conclusões sobre estes dados?")
                st.rerun()

else:
    # Tela inicial quando não há dados
    st.info("📤 Por favor, carregue um arquivo CSV na barra lateral para começar.")
    
    st.markdown("### 🎯 Como usar este agente:")
    st.markdown("""
    1. **📂 Carregue seu arquivo CSV** usando o botão na barra lateral
    2. **🤖 O agente será inicializado automaticamente**
    3. **💬 Digite perguntas em linguagem natural** no chat
    4. **⚡ O agente executa e responde automaticamente**
    5. **📊 Visualize gráficos e resultados** gerados
    6. **💡 Peça conclusões** baseadas nas análises
    
    ---
    
    ### 🌟 Diferenciais deste Agente:
    
    - **🧠 Inteligente:** Usa GPT-4 para raciocínio complexo
    - **🔧 Autônomo:** Executa código Python automaticamente
    - **📊 Completo:** Gera gráficos, estatísticas e análises
    - **💾 Memória:** Lembra de todas as análises realizadas
    - **🎯 Genérico:** Funciona com qualquer arquivo CSV
    - **🚀 Execução Automática:** Sem necessidade de confirmação manual
    
    ---
    
    ### 📝 Notas da Versão:
    
    Esta versão integra o poder do LangChain Agent com a interface familiar do desafio_Extra.py:
    - ✅ Mantém o visual e estrutura original
    - ✅ Remove sistema de pending_intent (execução automática)
    - ✅ Integra com arquitetura ReAct do agente
    - ✅ Adiciona visualização de raciocínio (opcional)
    - ✅ Preserva funcionalidades de exportação
    """)

# Rodapé
st.markdown('<div class="footer">Protótipo desenvolvido para Atividade Extra – I2A2 | Versão Integrada com LangChain Agent</div>', 
            unsafe_allow_html=True)