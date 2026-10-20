from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    BASE_DIR / ".env"
)


from architectures.decentralized import (
    ArquiteturaDescentralizada
)

from metrics.exporter import salvar_resultado_excel


def main():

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

    sistema = ArquiteturaDescentralizada()

    resultado = sistema.executar(
        tarefa
    )

    metricas = resultado["metricas"]

    # ==========================================
    # RODADA 1
    # ==========================================

    print("\n==============================")
    print("PESQUISADOR - RESPOSTA INICIAL")
    print("==============================")
    print(resultado["pesquisa_inicial"])

    print("\n==============================")
    print("ANALISTA - RESPOSTA INICIAL")
    print("==============================")
    print(resultado["analise_inicial"])

    print("\n==============================")
    print("AVALIADOR - RESPOSTA INICIAL")
    print("==============================")
    print(resultado["avaliacao_inicial"])

    # ==========================================
    # RODADA 2
    # ==========================================

    print("\n==============================")
    print("PESQUISADOR - RESPOSTA REVISADA")
    print("==============================")
    print(resultado["pesquisa_revisada"])

    print("\n==============================")
    print("ANALISTA - RESPOSTA REVISADA")
    print("==============================")
    print(resultado["analise_revisada"])

    print("\n==============================")
    print("AVALIADOR - RESPOSTA REVISADA")
    print("==============================")
    print(resultado["avaliacao_revisada"])

    # ==========================================
    # RESPOSTA FINAL
    # ==========================================

    print("\n==============================")
    print("RESPOSTA FINAL")
    print("==============================")
    print(resultado["resposta_final"])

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
        f"Memória média: "
        f"{metricas['memory_average_mb']:.2f} MB"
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
    # FLUXO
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
    # EXCEL
    # ==========================================

    salvar_resultado_excel(
        metricas=metricas,
        arquitetura="Descentralizada",
        tarefa=tarefa_id,
        execucao=execucao,
        resposta_final=resultado[
            "resposta_final"
        ]
    )


if __name__ == "__main__":
    main()