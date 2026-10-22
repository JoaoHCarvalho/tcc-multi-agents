
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
# .venv\Scripts\Activate.ps1
# python src/main.py

from pathlib import Path
from dotenv import load_dotenv

# ==========================================
# CONFIGURAÇÃO INICIAL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

from task1 import TAREFAS

from architectures.centralized import ArquiteturaCentralizada
from architectures.decentralized import ArquiteturaDescentralizada
from architectures.hierarchical import ArquiteturaHierarquica

from metrics.exporter import salvar_resultado_excel


# ==========================================
# CONFIGURAÇÃO DO EXPERIMENTO
# ==========================================

ARQUITETURA = "descentralizada"
TAREFA_ID = "T01"
EXECUCAO = 10


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def exibir_secao(titulo, conteudo):
    print("\n==============================")
    print(titulo)
    print("==============================")
    print(conteudo)


def exibir_metrica(nome, valor, unidade=""):
    if valor is None:
        print(f"{nome}: indisponível")
    elif isinstance(valor, (int, float)):
        print(f"{nome}: {valor:.2f}{unidade}")
    else:
        print(f"{nome}: {valor}")


def criar_arquitetura(nome):
    arquiteturas = {
        "centralizada": ArquiteturaCentralizada,
        "descentralizada": ArquiteturaDescentralizada,
        "hierarquica": ArquiteturaHierarquica
    }

    if nome not in arquiteturas:
        raise ValueError(
            f"Arquitetura desconhecida: {nome}"
        )

    return arquiteturas[nome]()


# ==========================================
# EXIBIÇÃO DAS RESPOSTAS
# ==========================================

def exibir_respostas(resultado, arquitetura):

    if arquitetura == "centralizada":

        exibir_secao(
            "PLANEJAMENTO DO COORDENADOR",
            resultado["planejamento"]
        )

        exibir_secao(
            "RESPOSTA DO PESQUISADOR",
            resultado["pesquisa"]
        )

        exibir_secao(
            "RESPOSTA DO ANALISTA",
            resultado["analise"]
        )

        exibir_secao(
            "RESPOSTA DO AVALIADOR",
            resultado["avaliacao"]
        )

    elif arquitetura == "descentralizada":

        exibir_secao(
            "PESQUISA INICIAL",
            resultado["pesquisa_inicial"]
        )

        exibir_secao(
            "ANÁLISE INICIAL",
            resultado["analise_inicial"]
        )

        exibir_secao(
            "AVALIAÇÃO INICIAL",
            resultado["avaliacao_inicial"]
        )

        exibir_secao(
            "PESQUISA REVISADA",
            resultado["pesquisa_revisada"]
        )

        exibir_secao(
            "ANÁLISE REVISADA",
            resultado["analise_revisada"]
        )

        exibir_secao(
            "AVALIAÇÃO REVISADA",
            resultado["avaliacao_revisada"]
        )
    
    elif arquitetura == "hierarquica":

        exibir_secao(
            "PLANEJAMENTO GERAL",
            resultado["planejamento_geral"]
        )

        exibir_secao(
            "PLANO DO SUPERVISOR A",
            resultado["plano_supervisor_a"]
        )

        exibir_secao(
            "PLANO DO SUPERVISOR B",
            resultado["plano_supervisor_b"]
        )

        exibir_secao(
            "RESPOSTA DO PESQUISADOR",
            resultado["pesquisa"]
        )

        exibir_secao(
            "RESPOSTA DO ANALISTA",
            resultado["analise"]
        )

        exibir_secao(
            "RESPOSTA DO AVALIADOR",
            resultado["avaliacao"]
        )

        exibir_secao(
            "RESULTADO DO SUPERVISOR A",
            resultado["resultado_supervisor_a"]
        )

        exibir_secao(
            "RESULTADO DO SUPERVISOR B",
            resultado["resultado_supervisor_b"]
        )


    exibir_secao(
        "RESPOSTA FINAL",
        resultado["resposta_final"]
    )


# ==========================================
# EXIBIÇÃO DAS MÉTRICAS
# ==========================================

def exibir_metricas(metricas):

    exibir_secao("MÉTRICAS GERAIS", "")

    exibir_metrica(
        "Tempo de execução",
        metricas.get("execution_time_seconds"),
        " s"
    )

    for nome, chave in [
        ("Tokens de entrada", "input_tokens"),
        ("Tokens de saída", "output_tokens"),
        ("Tokens de raciocínio", "reasoning_tokens"),
        ("Tokens totais", "total_tokens"),
        ("Chamadas ao LLM", "llm_calls"),
        ("Mensagens entre agentes", "messages_sent")
    ]:
        exibir_metrica(nome, metricas.get(chave))

    exibir_secao("PROCESSO PYTHON", "")

    for nome, chave, unidade in [
        ("CPU média", "cpu_average_percent", "%"),
        ("CPU máxima", "cpu_peak_percent", "%"),
        ("Memória inicial", "memory_initial_mb", " MB"),
        ("Memória média", "memory_average_mb", " MB"),
        ("Memória final", "memory_final_mb", " MB"),
        ("Memória máxima", "memory_peak_mb", " MB")
    ]:
        exibir_metrica(nome, metricas.get(chave), unidade)

    exibir_secao("SISTEMA OPERACIONAL", "")

    for nome, chave, unidade in [
        ("CPU média", "system_cpu_average_percent", "%"),
        ("CPU máxima", "system_cpu_peak_percent", "%"),
        ("RAM média", "system_ram_average_mb", " MB"),
        ("RAM máxima", "system_ram_peak_mb", " MB")
    ]:
        exibir_metrica(nome, metricas.get(chave), unidade)

    exibir_secao("PROCESSOS OLLAMA", "")

    for nome, chave, unidade in [
        ("CPU média", "ollama_cpu_average_percent", "%"),
        ("CPU máxima", "ollama_cpu_peak_percent", "%"),
        ("RAM média", "ollama_memory_average_mb", " MB"),
        ("RAM máxima", "ollama_memory_peak_mb", " MB")
    ]:
        exibir_metrica(nome, metricas.get(chave), unidade)

    exibir_secao("GPU NVIDIA", "")

    for nome, chave, unidade in [
        ("GPU média", "gpu_average_percent", "%"),
        ("GPU máxima", "gpu_peak_percent", "%"),
        ("VRAM média", "vram_average_mb", " MB"),
        ("VRAM máxima", "vram_peak_mb", " MB")
    ]:
        exibir_metrica(nome, metricas.get(chave), unidade)

    exibir_secao("CHAMADAS POR AGENTE", "")

    for agente, quantidade in metricas.get(
        "agent_calls", {}
    ).items():
        print(f"{agente}: {quantidade}")

    exibir_secao("TOKENS POR AGENTE", "")

    for agente, tokens in metricas.get(
        "agent_tokens", {}
    ).items():

        print(f"\n{agente.upper()}")

        for nome, chave in [
            ("Entrada", "input_tokens"),
            ("Saída", "output_tokens"),
            ("Raciocínio", "reasoning_tokens"),
            ("Total", "total_tokens")
        ]:
            print(f"  {nome}: {tokens.get(chave, 0)}")

    exibir_secao("FLUXO DAS MENSAGENS", "")

    for mensagem in metricas.get("message_log", []):
        print(
            f"{mensagem['sender']} "
            f"-> {mensagem['receiver']}"
        )


# ==========================================
# FUNÇÃO PRINCIPAL
# ==========================================

def main():

    tarefa = TAREFAS[TAREFA_ID]

    sistema = criar_arquitetura(
        ARQUITETURA
    )

    print(f"\nArquitetura: {ARQUITETURA}")
    print(f"Tarefa: {TAREFA_ID}")
    print(f"Execução: {EXECUCAO}")

    resultado = sistema.executar(tarefa)

    metricas = resultado["metricas"]

    exibir_respostas(
        resultado,
        ARQUITETURA
    )

    exibir_metricas(metricas)

    # ======================================
    # EXPORTAÇÃO PARA EXCEL
    # ======================================

    salvar_resultado_excel(
        metricas=metricas,
        arquitetura=ARQUITETURA.capitalize(),
        tarefa=TAREFA_ID,
        execucao=EXECUCAO,
        resposta_final=resultado["resposta_final"]
    )

    exibir_secao(
        "EXECUÇÃO FINALIZADA",
        "Resultados exportados com sucesso."
    )


if __name__ == "__main__":
    main()
