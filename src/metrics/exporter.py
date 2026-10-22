
import os

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter


# ==========================================
# CONFIGURAÇÃO DAS COLUNAS
# ==========================================

COLUNAS = [
    ("Arquitetura", None),
    ("Tarefa", None),
    ("Execução", None),

    ("Tempo de Execução (s)", "execution_time_seconds"),

    ("Tokens de Entrada", "input_tokens"),
    ("Tokens de Saída", "output_tokens"),
    ("Tokens de Raciocínio", "reasoning_tokens"),
    ("Tokens Totais", "total_tokens"),

    ("Chamadas ao LLM", "llm_calls"),
    ("Mensagens entre Agentes", "messages_sent"),

    # Processo Python
    ("CPU Média (%)", "cpu_average_percent"),
    ("CPU Máxima (%)", "cpu_peak_percent"),

    ("Memória Inicial (MB)", "memory_initial_mb"),
    ("Memória Média (MB)", "memory_average_mb"),
    ("Memória Final (MB)", "memory_final_mb"),
    ("Memória Máxima (MB)", "memory_peak_mb"),

    ("Resposta Final", None),

    # Sistema operacional
    ("CPU Sistema Média (%)", "system_cpu_average_percent"),
    ("CPU Sistema Máxima (%)", "system_cpu_peak_percent"),

    ("RAM Sistema Média (MB)", "system_ram_average_mb"),
    ("RAM Sistema Máxima (MB)", "system_ram_peak_mb"),

    # Processos Ollama
    ("CPU Ollama Média (%)", "ollama_cpu_average_percent"),
    ("CPU Ollama Máxima (%)", "ollama_cpu_peak_percent"),

    ("RAM Ollama Média (MB)", "ollama_memory_average_mb"),
    ("RAM Ollama Máxima (MB)", "ollama_memory_peak_mb"),

    # GPU NVIDIA
    ("GPU Média (%)", "gpu_average_percent"),
    ("GPU Máxima (%)", "gpu_peak_percent"),

    ("VRAM Média (MB)", "vram_average_mb"),
    ("VRAM Máxima (MB)", "vram_peak_mb")
]


# ==========================================
# CONVERSÃO DE TEXTO
# ==========================================

def converter_para_texto(valor):
    """
    Converte respostas em texto para armazenamento
    nas células do Excel.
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
                    textos.append(str(texto))

            elif isinstance(item, str):
                textos.append(item)

            else:
                textos.append(str(item))

        return "\n".join(textos)

    return str(valor)


# ==========================================
# FORMATAÇÃO
# ==========================================

def formatar_cabecalho(sheet):
    """
    Cria ou atualiza os cabeçalhos,
    preservando as linhas existentes.
    """

    for indice, (nome, _) in enumerate(COLUNAS, start=1):
        celula = sheet.cell(
            row=1,
            column=indice
        )

        celula.value = nome
        celula.font = Font(bold=True)
        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

        letra = get_column_letter(indice)

        if nome == "Resposta Final":
            largura = 70

        elif nome in ("Arquitetura", "Tarefa"):
            largura = 20

        elif nome == "Execução":
            largura = 12

        else:
            largura = 25

        sheet.column_dimensions[letra].width = largura

    sheet.freeze_panes = "A2"
    sheet.row_dimensions[1].height = 35


# ==========================================
# CONVERSÃO DE VALORES
# ==========================================

def preparar_valor(valor):
    """
    Arredonda valores decimais e mantém
    valores inteiros e textos.
    """

    if valor is None:
        return None

    if isinstance(valor, float):
        return round(valor, 4)

    if isinstance(valor, (int, str)):
        return valor

    return converter_para_texto(valor)


# ==========================================
# EXPORTAÇÃO PARA EXCEL
# ==========================================

def salvar_resultado_excel(
    metricas,
    arquitetura,
    tarefa,
    execucao,
    resposta_final=None,
    caminho="results/resultados.xlsx"
):
    """
    Salva os resultados de uma execução
    em uma planilha Excel.

    Caso o arquivo já exista, acrescenta
    uma nova linha sem apagar os resultados.

    Também atualiza o cabeçalho para
    incluir as novas métricas.
    """

    # --------------------------------------
    # 1. CRIAR DIRETÓRIO
    # --------------------------------------

    diretorio = os.path.dirname(caminho)

    if diretorio:
        os.makedirs(
            diretorio,
            exist_ok=True
        )

    # --------------------------------------
    # 2. ABRIR OU CRIAR WORKBOOK
    # --------------------------------------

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

    # --------------------------------------
    # 3. ATUALIZAR CABEÇALHO
    # --------------------------------------

    formatar_cabecalho(sheet)

    # --------------------------------------
    # 4. PREPARAR RESPOSTA FINAL
    # --------------------------------------

    resposta_final = converter_para_texto(
        resposta_final
    )

    # --------------------------------------
    # 5. CONSTRUIR LINHA
    # --------------------------------------

    linha = []

    for indice, (_, chave) in enumerate(COLUNAS):

        if indice == 0:
            valor = arquitetura

        elif indice == 1:
            valor = tarefa

        elif indice == 2:
            valor = execucao

        elif indice == 16:
            valor = resposta_final

        else:
            valor = metricas.get(chave)

        linha.append(
            preparar_valor(valor)
        )

    # --------------------------------------
    # 6. ADICIONAR RESULTADO
    # --------------------------------------

    sheet.append(linha)

    linha_atual = sheet.max_row

    # --------------------------------------
    # 7. FORMATAR RESPOSTA FINAL
    # --------------------------------------

    celula_resposta = sheet.cell(
        row=linha_atual,
        column=17
    )

    celula_resposta.alignment = Alignment(
        vertical="top",
        wrap_text=True
    )

    # --------------------------------------
    # 8. SALVAR ARQUIVO
    # --------------------------------------

    workbook.save(caminho)

    print(
        f"\nResultado salvo em: {caminho}"
    )
