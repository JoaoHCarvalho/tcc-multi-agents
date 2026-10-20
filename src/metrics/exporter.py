import os

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment


def converter_para_texto(valor):
    """
    Converte valores complexos em texto para que
    possam ser armazenados em uma célula do Excel.
    """

    if valor is None:
        return ""

    if isinstance(valor, str):
        return valor

    if isinstance(valor, list):

        textos = []

        for item in valor:

            if isinstance(item, dict):

                texto = item.get("text")

                if texto:
                    textos.append(texto)

            elif isinstance(item, str):
                textos.append(item)

            else:
                textos.append(str(item))

        return "\n".join(textos)

    return str(valor)


def salvar_resultado_excel(
    metricas,
    arquitetura,
    tarefa,
    execucao,
    resposta_final=None,
    caminho="results/resultados.xlsx"
):


    diretorio = os.path.dirname(caminho)

    if diretorio:
        os.makedirs(
            diretorio,
            exist_ok=True
        )


    if os.path.exists(caminho):

        workbook = load_workbook(caminho)

        if "Resultados" in workbook.sheetnames:
            sheet = workbook["Resultados"]
        else:
            sheet = workbook.create_sheet(
                "Resultados"
            )

    else:

        workbook = Workbook()

        sheet = workbook.active

        sheet.title = "Resultados"

    if sheet.max_row == 1 and sheet["A1"].value is None:

        cabecalhos = [
            "Arquitetura",
            "Tarefa",
            "Execução",

            "Tempo de Execução (s)",

            "Tokens de Entrada",
            "Tokens de Saída",
            "Tokens de Raciocínio",
            "Tokens Totais",

            "Chamadas ao LLM",
            "Mensagens entre Agentes",

            "CPU Média (%)",
            "CPU Máxima (%)",

            "Memória Inicial (MB)",
            "Memória Média (MB)",
            "Memória Final (MB)",
            "Memória Máxima (MB)",

            "Resposta Final"
        ]

        sheet.append(cabecalhos)

        for cell in sheet[1]:

            cell.font = Font(
                bold=True
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

        sheet.freeze_panes = "A2"

    resposta_final = converter_para_texto(
        resposta_final
    )

    sheet.append([
        arquitetura,
        tarefa,
        execucao,

        round(
            metricas["execution_time_seconds"],
            4
        ),

        metricas["input_tokens"],
        metricas["output_tokens"],
        metricas["reasoning_tokens"],
        metricas["total_tokens"],

        metricas["llm_calls"],
        metricas["messages_sent"],

        round(
            metricas["cpu_average_percent"],
            4
        ),

        round(
            metricas["cpu_peak_percent"],
            4
        ),

        round(
            metricas["memory_initial_mb"],
            4
        ),

        round(
            metricas["memory_average_mb"],
            4
        ),

        round(
            metricas["memory_final_mb"],
            4
        ),

        round(
            metricas["memory_peak_mb"],
            4
        ),

        resposta_final
    ])

    larguras = {
        "A": 18,
        "B": 15,
        "C": 10,

        "D": 22,

        "E": 18,
        "F": 18,
        "G": 22,
        "H": 16,

        "I": 18,
        "J": 24,

        "K": 16,
        "L": 16,

        "M": 20,
        "N": 20,
        "O": 20,
        "P": 20,

        "Q": 70
    }

    for coluna, largura in larguras.items():

        sheet.column_dimensions[
            coluna
        ].width = largura

    for cell in sheet["Q"]:

        cell.alignment = Alignment(
            vertical="top",
            wrap_text=True
        )

    workbook.save(caminho)

    print(
        f"\nResultado salvo em: "
        f"{caminho}"
    )