"""Utilitários para manipulação e exibição de gráficos"""

import os
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Optional
from config.settings import Settings


class PlotHandler:
    """Gerenciador de gráficos"""
    
    def __init__(self, output_dir: str = Settings.PLOTS_DIR):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Configurar estilo padrão
        self._setup_style()
    
    def _setup_style(self):
        """Configura estilo padrão dos gráficos"""
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = Settings.FIGURE_SIZE
        plt.rcParams['figure.dpi'] = 100
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.labelsize'] = 11
        plt.rcParams['axes.titlesize'] = 12
        plt.rcParams['xtick.labelsize'] = 9
        plt.rcParams['ytick.labelsize'] = 9
        plt.rcParams['legend.fontsize'] = 9
    
    def save_plot(
        self,
        filename: str,
        dpi: int = 300,
        bbox_inches: str = 'tight'
    ) -> str:
        """
        Salva o gráfico matplotlib atual
        
        Args:
            filename: Nome do arquivo (sem extensão)
            dpi: Resolução
            bbox_inches: Configuração de margens
        
        Returns:
            Caminho completo do arquivo salvo
        """
        # Limpar nome do arquivo
        safe_name = "".join(
            c for c in filename if c.isalnum() or c in (' ', '-', '_')
        ).strip()
        safe_name = safe_name.replace(' ', '_')
        
        # Adicionar extensão
        if not safe_name.endswith('.png'):
            safe_name += '.png'
        
        filepath = os.path.join(self.output_dir, safe_name)
        
        # Salvar
        plt.tight_layout()
        plt.savefig(filepath, dpi=dpi, bbox_inches=bbox_inches)
        plt.close()
        
        return filepath
    
    def get_all_plots(self) -> List[str]:
        """Retorna lista de todos os gráficos salvos"""
        plots = []
        if os.path.exists(self.output_dir):
            plots = [
                os.path.join(self.output_dir, f)
                for f in os.listdir(self.output_dir)
                if f.endswith('.png')
            ]
        return sorted(plots)
    
    def clear_plots(self):
        """Remove todos os gráficos salvos"""
        for plot in self.get_all_plots():
            try:
                os.remove(plot)
            except:
                pass
    
    def get_plot_count(self) -> int:
        """Retorna quantidade de gráficos salvos"""
        return len(self.get_all_plots())


# Funções auxiliares para uso rápido
def save_current_plot(filename: str) -> str:
    """Salva o gráfico atual - função helper"""
    handler = PlotHandler()
    return handler.save_plot(filename)


def get_saved_plots() -> List[str]:
    """Retorna lista de gráficos salvos - função helper"""
    handler = PlotHandler()
    return handler.get_all_plots()


def clear_all_plots():
    """Remove todos os gráficos - função helper"""
    handler = PlotHandler()
    handler.clear_plots()