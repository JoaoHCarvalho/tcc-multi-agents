#Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
#.venv\Scripts\Activate.ps1
#python src/main.py

from pathlib import Path

from dotenv import load_dotenv


# ==========================================
# CARREGAR .ENV
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    BASE_DIR / ".env"
)


from architectures.centralized import ArquiteturaCentralizada
from metrics.exporter import salvar_resultado_excel


def main():

    # ==========================================
    # CONFIGURAÇÃO DO EXPERIMENTO
    # ==========================================

    tarefa_id = "T01"

    execucao = 10

    tarefa = """
Uma biblioteca universitária deseja desenvolver
um sistema para recomendar livros aos estudantes.

Proponha uma solução considerando:

- personalização;
- desempenho;
- facilidade de manutenção.
"""

    # ==========================================
    # EXECUTAR ARQUITETURA
    # ==========================================

    sistema = ArquiteturaCentralizada()

    resultado = sistema.executar(
        tarefa
    )

    metricas = resultado["metricas"]

    # ==========================================
    # COORDENADOR - PLANEJAMENTO
    # ==========================================

    print("\n==============================")
    print("PLANEJAMENTO DO COORDENADOR")
    print("==============================")

    print(
        resultado["planejamento"]
    )

    # ==========================================
    # PESQUISADOR
    # ==========================================

    print("\n==============================")
    print("RESPOSTA DO PESQUISADOR")
    print("==============================")

    print(
        resultado["pesquisa"]
    )

    # ==========================================
    # ANALISTA
    # ==========================================

    print("\n==============================")
    print("RESPOSTA DO ANALISTA")
    print("==============================")

    print(
        resultado["analise"]
    )

    # ==========================================
    # AVALIADOR
    # ==========================================

    print("\n==============================")
    print("RESPOSTA DO AVALIADOR")
    print("==============================")

    print(
        resultado["avaliacao"]
    )

    # ==========================================
    # RESPOSTA FINAL
    # ==========================================

    print("\n==============================")
    print("RESPOSTA FINAL DO COORDENADOR")
    print("==============================")

    print(
        resultado["resposta_final"]
    )

    # ==========================================
    # MÉTRICAS
    # ==========================================

    print("\n==============================")
    print("MÉTRICAS")
    print("==============================")

    print(
        f"Tempo de execução: "
        f"{metricas['execution_time_seconds']:.2f} s"
    )

    print(
        f"Tokens de entrada: "
        f"{metricas['input_tokens']}"
    )

    print(
        f"Tokens de saída: "
        f"{metricas['output_tokens']}"
    )

    print(
        f"Tokens de raciocínio: "
        f"{metricas['reasoning_tokens']}"
    )

    print(
        f"Tokens totais: "
        f"{metricas['total_tokens']}"
    )

    print(
        f"Chamadas ao LLM: "
        f"{metricas['llm_calls']}"
    )

    print(
        f"Mensagens entre agentes: "
        f"{metricas['messages_sent']}"
    )

    print(
        f"CPU média: "
        f"{metricas['cpu_average_percent']:.2f}%"
    )

    print(
        f"CPU máxima: "
        f"{metricas['cpu_peak_percent']:.2f}%"
    )

    print(
        f"Memória inicial: "
        f"{metricas['memory_initial_mb']:.2f} MB"
    )

    print(
        f"Memória média: "
        f"{metricas['memory_average_mb']:.2f} MB"
    )

    print(
        f"Memória final: "
        f"{metricas['memory_final_mb']:.2f} MB"
    )

    print(
        f"Memória máxima: "
        f"{metricas['memory_peak_mb']:.2f} MB"
    )

    # ==========================================
    # CHAMADAS POR AGENTE
    # ==========================================

    print("\n==============================")
    print("CHAMADAS POR AGENTE")
    print("==============================")

    for agente, quantidade in metricas[
        "agent_calls"
    ].items():

        print(
            f"{agente}: {quantidade}"
        )

    # ==========================================
    # TOKENS POR AGENTE
    # ==========================================

    print("\n==============================")
    print("TOKENS POR AGENTE")
    print("==============================")

    for agente, tokens in metricas[
        "agent_tokens"
    ].items():

        print(
            f"\n{agente.upper()}"
        )

        print(
            f"  Entrada: "
            f"{tokens['input_tokens']}"
        )

        print(
            f"  Saída: "
            f"{tokens['output_tokens']}"
        )

        print(
            f"  Raciocínio: "
            f"{tokens['reasoning_tokens']}"
        )

        print(
            f"  Total: "
            f"{tokens['total_tokens']}"
        )

    # ==========================================
    # FLUXO DAS MENSAGENS
    # ==========================================

    print("\n==============================")
    print("FLUXO DAS MENSAGENS")
    print("==============================")

    for mensagem in metricas[
        "message_log"
    ]:

        print(
            f"{mensagem['sender']} "
            f"-> "
            f"{mensagem['receiver']}"
        )

    # ==========================================
    # EXPORTAR PARA EXCEL
    # ==========================================

    salvar_resultado_excel(
        metricas=metricas,
        arquitetura="Centralizada",
        tarefa=tarefa_id,
        execucao=execucao,
        resposta_final=resultado[
            "resposta_final"
        ]
    )

    print("\n==============================")
    print("EXECUÇÃO FINALIZADA")
    print("==============================")


if __name__ == "__main__":
    main()