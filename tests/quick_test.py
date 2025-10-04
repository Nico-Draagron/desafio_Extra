"""
Exemplo de uso do agente de análise de CSV
Execute este arquivo para testar o agente localmente
"""

import pandas as pd
from agent.agent_core import create_agent
from utils.csv_handler import load_and_validate_csv, CSVHandler

def main():
    """Exemplo de uso completo do agente"""
    
    print("=" * 70)
    print("🤖 AGENTE DE ANÁLISE DE CSV - EXEMPLO DE USO")
    print("=" * 70)
    
    # 1. Carregar CSV
    print("\n📂 Carregando arquivo CSV...")
    csv_path = "Kaggle - Credit Card Fraud.csv"  # Substitua pelo seu arquivo
    
    try:
        df, validation = load_and_validate_csv(csv_path)
        
        # Exibir validação
        if not validation["is_valid"]:
            print("❌ Erros encontrados:")
            for error in validation["errors"]:
                print(f"   - {error}")
            return
        
        if validation["warnings"]:
            print("⚠️  Avisos:")
            for warning in validation["warnings"]:
                print(f"   - {warning}")
        
        # Exibir resumo
        print("\n" + CSVHandler.get_data_summary(df))
        
    except FileNotFoundError:
        print(f"❌ Arquivo não encontrado: {csv_path}")
        print("📝 Por favor, coloque o arquivo CSV na pasta raiz do projeto")
        return
    
    except Exception as e:
        print(f"❌ Erro ao carregar CSV: {e}")
        return
    
    # 2. Criar agente
    print("\n🤖 Inicializando agente inteligente...")
    agent = create_agent(df, verbose=True)
    print("✅ Agente criado com sucesso!\n")
    
    # 3. Fazer perguntas de exemplo
    perguntas = [
        "Quais são as principais estatísticas descritivas do dataset?",
        "Quantas transações fraudulentas existem? Qual a proporção?",
        "Crie um histograma da coluna Amount",
        "Existe correlação entre o tempo (Time) e o valor (Amount)?",
        "Quais são suas conclusões sobre este dataset?"
    ]
    
    print("=" * 70)
    print("💬 EXECUTANDO PERGUNTAS DE EXEMPLO")
    print("=" * 70)
    
    for i, pergunta in enumerate(perguntas, 1):
        print(f"\n{'='*70}")
        print(f"❓ Pergunta {i}: {pergunta}")
        print(f"{'='*70}\n")
        
        # Fazer pergunta
        resultado = agent.ask(pergunta)
        
        if resultado["success"]:
            print(f"✅ Resposta:\n{resultado['answer']}\n")
        else:
            print(f"❌ Erro: {resultado['error']}\n")
        
        print("-" * 70)
    
    # 4. Exibir estatísticas do agente
    print("\n" + "=" * 70)
    print("📊 ESTATÍSTICAS DO AGENTE")
    print("=" * 70)
    stats = agent.get_statistics()
    print(f"Total de mensagens: {stats['total_messages']}")
    print(f"Perguntas do usuário: {stats['user_questions']}")
    print(f"Shape do dataset: {stats['dataset_shape']}")
    
    # 5. Exibir histórico
    print("\n" + "=" * 70)
    print("📜 HISTÓRICO DA CONVERSA")
    print("=" * 70)
    print(agent.get_conversation_history())
    
    print("\n✅ Exemplo concluído!")
    print("📊 Gráficos salvos em: generated_plots/")


if __name__ == "__main__":
    main()