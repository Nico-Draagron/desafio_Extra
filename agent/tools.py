"""Ferramentas customizadas para o agente"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from langchain.tools import Tool
from langchain_experimental.utilities import PythonREPL
from typing import Dict, Any
from config.settings import Settings


class CSVAnalysisTools:
    """Classe para gerenciar ferramentas de análise de CSV"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.python_repl = PythonREPL()
        
        # Preparar ambiente Python com o DataFrame
        self._setup_python_environment()
    
    def _setup_python_environment(self):
        """Configura o ambiente Python com imports e DataFrame"""
        setup_code = f"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configurar estilo dos gráficos
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = {Settings.FIGURE_SIZE}

# DataFrame disponível
df = pd.DataFrame({self.df.to_dict('list')})
"""
        self.python_repl.run(setup_code)
    
    def execute_python(self, code: str) -> str:
        """Executa código Python no contexto do DataFrame"""
        try:
            result = self.python_repl.run(code)
            return str(result) if result else "Código executado com sucesso (sem output)"
        except Exception as e:
            return f"Erro ao executar código: {str(e)}"
    
    def save_current_plot(self, plot_name: str) -> str:
        """Salva o gráfico matplotlib atual"""
        try:
            # Limpar nome do arquivo
            safe_name = "".join(c for c in plot_name if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name.replace(' ', '_')
            
            filepath = os.path.join(Settings.PLOTS_DIR, f"{safe_name}.png")
            
            # Salvar figura atual
            plt.tight_layout()
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            return f"Gráfico salvo com sucesso em: {filepath}"
        except Exception as e:
            return f"Erro ao salvar gráfico: {str(e)}"
    
    def get_csv_info(self, info_type: str) -> str:
        """Retorna informações sobre o CSV"""
        try:
            info_type = info_type.lower().strip()
            
            if info_type == "columns":
                return f"Colunas: {list(self.df.columns)}"
            
            elif info_type == "shape":
                return f"Dimensões: {self.df.shape[0]} linhas x {self.df.shape[1]} colunas"
            
            elif info_type == "dtypes":
                return f"Tipos de dados:\n{self.df.dtypes.to_string()}"
            
            elif info_type == "sample":
                return f"Amostra dos dados:\n{self.df.head(10).to_string()}"
            
            elif info_type == "missing":
                missing = self.df.isnull().sum()
                missing = missing[missing > 0]
                if len(missing) == 0:
                    return "Não há valores faltantes no dataset"
                return f"Valores faltantes:\n{missing.to_string()}"
            
            else:
                return (
                    "Tipo de informação inválido. "
                    "Use: columns, shape, dtypes, sample, ou missing"
                )
        
        except Exception as e:
            return f"Erro ao obter informações: {str(e)}"
    
    def get_tools(self) -> list:
        """Retorna lista de ferramentas do LangChain"""
        
        tools = [
            Tool(
                name="python_repl",
                description=(
                    "Executa código Python para análise de dados. "
                    "O DataFrame está disponível como 'df'. "
                    "Use para cálculos, estatísticas, filtragens e transformações. "
                    "Bibliotecas disponíveis: pandas (pd), numpy (np), matplotlib.pyplot (plt), "
                    "seaborn (sns), scipy.stats (stats)."
                ),
                func=self.execute_python
            ),
            
            Tool(
                name="save_plot",
                description=(
                    "Salva o gráfico matplotlib/seaborn atual. "
                    "Use APÓS criar um gráfico com plt ou sns. "
                    "Input: nome descritivo para o arquivo (ex: 'histograma_valores')"
                ),
                func=self.save_current_plot
            ),
            
            Tool(
                name="csv_info",
                description=(
                    "Obtém informações sobre o CSV carregado. "
                    "Input: tipo de informação - 'columns', 'shape', 'dtypes', 'sample', ou 'missing'"
                ),
                func=self.get_csv_info
            )
        ]
        
        return tools


def create_analysis_tools(df: pd.DataFrame) -> list:
    """Factory function para criar ferramentas"""
    tool_manager = CSVAnalysisTools(df)
    return tool_manager.get_tools()