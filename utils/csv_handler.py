"""Utilitários para manipulação de arquivos CSV"""

import pandas as pd
import io
from typing import Union, Optional


class CSVHandler:
    """Gerenciador de arquivos CSV"""
    
    @staticmethod
    def load_csv(
        file_path_or_buffer: Union[str, io.BytesIO],
        encoding: str = 'utf-8',
        **kwargs
    ) -> pd.DataFrame:
        """
        Carrega arquivo CSV de forma robusta
        
        Args:
            file_path_or_buffer: Caminho do arquivo ou buffer
            encoding: Encoding do arquivo
            **kwargs: Argumentos adicionais para pd.read_csv
        
        Returns:
            DataFrame pandas
        """
        try:
            # Tentar com encoding especificado
            df = pd.read_csv(file_path_or_buffer, encoding=encoding, **kwargs)
            return df
        
        except UnicodeDecodeError:
            # Tentar encodings alternativos
            encodings = ['latin-1', 'iso-8859-1', 'cp1252']
            
            for enc in encodings:
                try:
                    df = pd.read_csv(file_path_or_buffer, encoding=enc, **kwargs)
                    print(f"⚠️ Arquivo carregado com encoding: {enc}")
                    return df
                except:
                    continue
            
            raise ValueError("Não foi possível determinar o encoding do arquivo")
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> dict:
        """
        Valida e retorna informações sobre o DataFrame
        
        Args:
            df: DataFrame a ser validado
        
        Returns:
            Dict com informações de validação
        """
        validation = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "info": {}
        }
        
        # Verificar se está vazio
        if df.empty:
            validation["is_valid"] = False
            validation["errors"].append("DataFrame está vazio")
            return validation
        
        # Informações básicas
        validation["info"] = {
            "rows": len(df),
            "columns": len(df.columns),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2,
            "column_names": list(df.columns),
            "dtypes": df.dtypes.to_dict()
        }
        
        # Verificar valores faltantes
        missing = df.isnull().sum()
        if missing.any():
            missing_info = missing[missing > 0].to_dict()
            validation["warnings"].append(
                f"Colunas com valores faltantes: {missing_info}"
            )
        
        # Verificar duplicatas
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            validation["warnings"].append(
                f"Encontradas {duplicates} linhas duplicadas"
            )
        
        # Verificar colunas sem nome
        unnamed_cols = [col for col in df.columns if 'Unnamed' in str(col)]
        if unnamed_cols:
            validation["warnings"].append(
                f"Colunas sem nome encontradas: {unnamed_cols}"
            )
        
        return validation
    
    @staticmethod
    def get_data_summary(df: pd.DataFrame) -> str:
        """
        Gera resumo textual dos dados
        
        Args:
            df: DataFrame
        
        Returns:
            String com resumo
        """
        summary = []
        summary.append("=" * 60)
        summary.append("RESUMO DO DATASET")
        summary.append("=" * 60)
        
        summary.append(f"\n📊 Dimensões: {df.shape[0]:,} linhas x {df.shape[1]} colunas")
        summary.append(f"💾 Tamanho em memória: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # Tipos de dados
        summary.append("\n📝 Tipos de Dados:")
        dtype_counts = df.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            summary.append(f"   - {dtype}: {count} colunas")
        
        # Valores faltantes
        missing = df.isnull().sum().sum()
        if missing > 0:
            missing_pct = (missing / (df.shape[0] * df.shape[1])) * 100
            summary.append(f"\n⚠️  Valores faltantes: {missing:,} ({missing_pct:.2f}%)")
        else:
            summary.append("\n✅ Sem valores faltantes")
        
        # Duplicatas
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            summary.append(f"⚠️  Linhas duplicadas: {duplicates:,}")
        
        # Colunas numéricas
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary.append(f"\n🔢 Colunas numéricas: {len(numeric_cols)}")
            summary.append(f"   {', '.join(numeric_cols[:5])}" + 
                          (" ..." if len(numeric_cols) > 5 else ""))
        
        # Colunas categóricas
        cat_cols = df.select_dtypes(include=['object', 'category']).columns
        if len(cat_cols) > 0:
            summary.append(f"\n📋 Colunas categóricas: {len(cat_cols)}")
            summary.append(f"   {', '.join(cat_cols[:5])}" + 
                          (" ..." if len(cat_cols) > 5 else ""))
        
        summary.append("\n" + "=" * 60)
        
        return "\n".join(summary)


def load_and_validate_csv(
    file_path_or_buffer: Union[str, io.BytesIO],
    **kwargs
) -> tuple[pd.DataFrame, dict]:
    """
    Carrega e valida CSV em uma única chamada
    
    Args:
        file_path_or_buffer: Caminho ou buffer do arquivo
        **kwargs: Argumentos para pd.read_csv
    
    Returns:
        Tupla (DataFrame, dict_validação)
    """
    handler = CSVHandler()
    df = handler.load_csv(file_path_or_buffer, **kwargs)
    validation = handler.validate_dataframe(df)
    
    return df, validation