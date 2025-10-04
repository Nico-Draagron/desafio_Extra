"""Núcleo principal do agente de análise de dados"""

import pandas as pd
from typing import Dict, Any, Optional
from langchain_experimental.agents.agent_toolkits.pandas.base import AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate

from config.settings import Settings
from agent.tools import create_analysis_tools
from agent.memory import create_agent_memory
from agent.prompts import SYSTEM_PROMPT


class CSVAnalystAgent:
    """Agente inteligente para análise exploratória de dados em CSV"""
    
    def __init__(
        self,
        df: pd.DataFrame,
        model_name: str = Settings.MODEL_NAME,
        temperature: float = Settings.TEMPERATURE,
        verbose: bool = Settings.VERBOSE
    ):
        """
        Inicializa o agente
        
        Args:
            df: DataFrame pandas com os dados
            model_name: Nome do modelo OpenAI
            temperature: Temperatura do modelo
            verbose: Se deve mostrar raciocínio do agente
        """
        self.df = df
        self.verbose = verbose
        
        # Inicializar LLM
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature
        )
        
        # Criar ferramentas
        self.tools = create_analysis_tools(df)
        
        # Criar memória
        self.memory = create_agent_memory(memory_type="buffer", llm=self.llm)
        
        # Criar agente
        self.agent_executor = self._create_agent()
        
        # Adicionar informações do dataset à memória
        self._initialize_context()
    
    def _get_dataset_info(self) -> str:
        """Gera resumo das informações do dataset"""
        info = []
        info.append(f"Nome das colunas: {list(self.df.columns)}")
        info.append(f"Dimensões: {self.df.shape[0]} linhas x {self.df.shape[1]} colunas")
        info.append(f"\nTipos de dados:")
        for col, dtype in self.df.dtypes.items():
            info.append(f"  - {col}: {dtype}")
        
        # Estatísticas básicas
        info.append(f"\nPrimeiras linhas do dataset:")
        info.append(self.df.head(3).to_string())
        
        return "\n".join(info)
    
    def _create_agent(self) -> AgentExecutor:
        """Cria o agente ReAct com ferramentas e memória"""
        
        # Criar prompt template
        prompt = PromptTemplate(
            template=SYSTEM_PROMPT,
            input_variables=["input", "agent_scratchpad", "chat_history"],
            partial_variables={
                "tools": "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools]),
                "tool_names": ", ".join([tool.name for tool in self.tools]),
                "dataset_info": self._get_dataset_info()
            }
        )
        
        # Criar agente ReAct
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Criar executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=self.verbose,
            max_iterations=Settings.MAX_ITERATIONS,
            handle_parsing_errors=True,
            return_intermediate_steps=True
        )
        
        return agent_executor
    
    def _initialize_context(self):
        """Adiciona contexto inicial sobre o dataset"""
        context_msg = (
            f"Um novo arquivo CSV foi carregado com {self.df.shape[0]} linhas "
            f"e {self.df.shape[1]} colunas. As colunas são: {list(self.df.columns)}"
        )
        
        self.memory.save_context(
            {"input": "[SISTEMA] Novo dataset carregado"},
            {"output": context_msg}
        )
    
    def ask(self, question: str) -> Dict[str, Any]:
        """
        Faz uma pergunta ao agente
        
        Args:
            question: Pergunta do usuário
        
        Returns:
            Dict com resposta e metadados
        """
        try:
            result = self.agent_executor.invoke({"input": question})
            
            return {
                "success": True,
                "answer": result.get("output", ""),
                "intermediate_steps": result.get("intermediate_steps", []),
                "error": None
            }
        
        except Exception as e:
            return {
                "success": False,
                "answer": "",
                "intermediate_steps": [],
                "error": str(e)
            }
    
    def get_conversation_history(self) -> str:
        """Retorna o histórico da conversa"""
        if hasattr(self.memory, 'chat_memory'):
            messages = self.memory.chat_memory.messages
            
            history = []
            for msg in messages:
                if msg.type == "human":
                    history.append(f"👤 Usuário: {msg.content}")
                else:
                    history.append(f"🤖 Agente: {msg.content}")
            
            return "\n\n".join(history)
        
        return "Sem histórico disponível"
    
    def reset(self):
        """Reseta a memória do agente"""
        self.memory.clear()
        self._initialize_context()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas sobre o uso do agente"""
        message_count = len(self.memory.chat_memory.messages) if hasattr(self.memory, 'chat_memory') else 0
        
        return {
            "total_messages": message_count,
            "user_questions": message_count // 2,
            "dataset_shape": self.df.shape,
            "dataset_columns": list(self.df.columns)
        }


def create_agent(df: pd.DataFrame, verbose: bool = True) -> CSVAnalystAgent:
    """
    Factory function para criar agente
    
    Args:
        df: DataFrame pandas
        verbose: Se deve mostrar logs detalhados
    
    Returns:
        Instância do agente configurada
    """
    return CSVAnalystAgent(df=df, verbose=verbose)