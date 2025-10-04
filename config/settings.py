import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

class Settings:
    """Configurações globais do projeto"""
    
    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    MODEL_NAME = "gpt-4-turbo-preview"  # ou "gpt-4" se preferir
    TEMPERATURE = 0.1  # Baixa temperatura para respostas mais precisas
    
    # Agente
    MAX_ITERATIONS = 10
    VERBOSE = True
    
    # Análise de Dados
    MAX_ROWS_DISPLAY = 100
    PLOT_STYLE = "seaborn-v0_8"
    FIGURE_SIZE = (12, 6)
    
    # Paths
    PLOTS_DIR = "generated_plots"
    TEMP_DIR = "temp_data"
    
    @classmethod
    def validate(cls):
        """Valida se as configurações necessárias estão presentes"""
        if not cls.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY não encontrada. "
                "Crie um arquivo .env com sua chave da OpenAI"
            )
        
        # Criar diretórios necessários
        os.makedirs(cls.PLOTS_DIR, exist_ok=True)
        os.makedirs(cls.TEMP_DIR, exist_ok=True)

# Validar ao importar
Settings.validate()