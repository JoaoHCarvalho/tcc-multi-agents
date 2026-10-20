from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    BASE_DIR / ".env"
)


from architectures.hierarchical import (
    ArquiteturaHierarquica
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

    sistema = ArquiteturaHierarquica()

    resultado = sistema.executar(
        tarefa
    )

    metricas = resultado["metricas"]

    # ==========================================
    # COORDENADOR GERAL
    # ==========================================

    print("\n==============================")
    print("PLANEJAMENTO DO COORDENADOR GERAL")
    print("==============================")

    print(
        resultado["planejamento_geral"]
    )

    # ==========================================
    # SUPERVISOR A
    # ==========================================

    print("\n==============================")
    print("PLANO DO SUPERVISOR A")
    print("==============================")

    print(
        resultado["plano_supervisor_a"]
    )

    # ==========================================
    # SUPERVISOR B
    # ==========================================

    print("\n==============================")
    print("PLANO DO SUPERVISOR B")
    print("==============================")

    print(
        resultado["plano_supervisor_b"]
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
    # CONSOLIDAÇÃO DO SUPERVISOR A
    # ==========================================

    print("\n==============================")
    print("RESULTADO DO SUPERVISOR A")
    print("==============================")

    print(
        resultado["resultado_supervisor_a"]
    )

    # ==========================================
    # CONSOLIDAÇÃO DO SUPERVISOR B
    # ==========================================

    print("\n==============================")
    print("RESULTADO DO SUPERVISOR B")
    print("==============================")

    print(
        resultado["resultado_supervisor_b"]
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
    # MÉTRICAS GERAIS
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
        arquitetura="Hierárquica",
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