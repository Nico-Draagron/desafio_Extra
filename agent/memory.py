"""Configuração de memória para o agente"""

from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
from langchain_openai import ChatOpenAI
from typing import Optional


class AgentMemory:
    """Gerenciador de memória do agente"""
    
    def __init__(self, memory_type: str = "buffer", llm: Optional[ChatOpenAI] = None):
        """
        Inicializa a memória do agente
        
        Args:
            memory_type: Tipo de memória ("buffer" ou "summary")
            llm: Modelo de linguagem (necessário para summary memory)
        """
        self.memory_type = memory_type
        
        if memory_type == "buffer":
            self.memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="output"
            )
        
        elif memory_type == "summary":
            if llm is None:
                raise ValueError("LLM é necessário para summary memory")
            
            self.memory = ConversationSummaryMemory(
                llm=llm,
                memory_key="chat_history",
                return_messages=True,
                output_key="output"
            )
        
        else:
            raise ValueError(f"Tipo de memória inválido: {memory_type}")
    
    def get_memory(self):
        """Retorna o objeto de memória"""
        return self.memory
    
    def clear(self):
        """Limpa a memória"""
        self.memory.clear()
    
    def get_history(self) -> str:
        """Retorna histórico da conversa em formato legível"""
        if hasattr(self.memory, 'chat_memory'):
            messages = self.memory.chat_memory.messages
            
            history = []
            for msg in messages:
                role = "Usuário" if msg.type == "human" else "Agente"
                history.append(f"{role}: {msg.content}\n")
            
            return "\n".join(history)
        
        return "Sem histórico disponível"
    
    def add_context(self, key: str, value: str):
        """Adiciona contexto adicional à memória"""
        self.memory.save_context(
            {"input": f"[CONTEXTO] {key}"},
            {"output": value}
        )


def create_agent_memory(
    memory_type: str = "buffer",
    llm: Optional[ChatOpenAI] = None
) -> ConversationBufferMemory:
    """
    Factory function para criar memória do agente
    
    Args:
        memory_type: Tipo de memória desejada
        llm: Modelo de linguagem
    
    Returns:
        Objeto de memória configurado
    """
    memory_manager = AgentMemory(memory_type=memory_type, llm=llm)
    return memory_manager.get_memory()