# CSV Analyst Agent

Agente conversacional para análise de arquivos CSV com Streamlit, LLMs e ferramentas de EDA.

## Estrutura
- `config/`: Configurações globais
- `agent/`: Núcleo do agente, ferramentas, memória, prompts
- `utils/`: Manipulação de CSV e gráficos
- `streamlit_app.py`: App principal
- `desafio_Extra.py`: Arquivo legado
- `tests/`: Testes rápidos

## Como rodar
1. Instale dependências: `pip install -r requirements.txt`
2. Configure `.env`
3. Execute: `streamlit run streamlit_app.py`
