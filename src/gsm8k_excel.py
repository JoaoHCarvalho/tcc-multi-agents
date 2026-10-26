"""Sincroniza resultados GSM8K de arquivos JSONL para uma aba Excel.

A chave única é (arquivo JSONL, arquitetura, questão); novos pilotos em
arquivos distintos são preservados como execuções independentes.
"""
import json
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

METRIC_COLUMNS = [
    ('Tempo de Execução (s)', 'execution_time_seconds'),
    ('Tokens de Entrada', 'input_tokens'),
    ('Tokens de Saída', 'output_tokens'),
    ('Tokens de Raciocínio', 'reasoning_tokens'),
    ('Tokens Totais', 'total_tokens'),
    ('Chamadas ao LLM', 'llm_calls'),
    ('Mensagens entre Agentes', 'messages_sent'),
    ('CPU Média (%)', 'cpu_average_percent'),
    ('CPU Máxima (%)', 'cpu_peak_percent'),
    ('Memória Inicial (MB)', 'memory_initial_mb'),
    ('Memória Média (MB)', 'memory_average_mb'),
    ('Memória Final (MB)', 'memory_final_mb'),
    ('Memória Máxima (MB)', 'memory_peak_mb'),
    ('CPU Sistema Média (%)', 'system_cpu_average_percent'),
    ('CPU Sistema Máxima (%)', 'system_cpu_peak_percent'),
    ('RAM Sistema Média (MB)', 'system_ram_average_mb'),
    ('RAM Sistema Máxima (MB)', 'system_ram_peak_mb'),
    ('CPU Ollama Média (%)', 'ollama_cpu_average_percent'),
    ('CPU Ollama Máxima (%)', 'ollama_cpu_peak_percent'),
    ('RAM Ollama Média (MB)', 'ollama_memory_average_mb'),
    ('RAM Ollama Máxima (MB)', 'ollama_memory_peak_mb'),
    ('GPU Média (%)', 'gpu_average_percent'),
    ('GPU Máxima (%)', 'gpu_peak_percent'),
    ('VRAM Média (MB)', 'vram_average_mb'),
    ('VRAM Máxima (MB)', 'vram_peak_mb'),
]
HEADERS = ['Arquivo de Origem', 'Arquitetura', 'Questão ID', 'Status',
           'Correta', 'Resposta Esperada', 'Resposta Extraída', 'Data UTC',
           'Enunciado', 'Resposta Final', 'Erro'] + [name for name, _ in METRIC_COLUMNS]


def _cell_value(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return json.dumps(value, ensure_ascii=False, default=str)


def sincronizar_jsonl_excel(jsonl_paths, excel_path='results/resultados.xlsx'):
    """Inclui execuções ainda não registradas. Retorna número de linhas novas."""
    excel_path = Path(excel_path)
    if excel_path.exists():
        workbook = load_workbook(excel_path)
    else:
        workbook = Workbook()
        workbook.active.title = 'Resultados'
    if 'GSM8K' in workbook:
        sheet = workbook['GSM8K']
        existing_headers = [cell.value for cell in sheet[1]]
        if existing_headers != HEADERS:
            raise ValueError('A aba GSM8K existente tem colunas diferentes. Faça backup e revise antes de continuar.')
    else:
        sheet = workbook.create_sheet('GSM8K')
        sheet.append(HEADERS)
        sheet.freeze_panes = 'A2'
        sheet.auto_filter.ref = f'A1:{get_column_letter(len(HEADERS))}1'
        for col, header in enumerate(HEADERS, 1):
            cell = sheet.cell(1, col)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='243B53')
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            width = 65 if header in ('Enunciado', 'Resposta Final') else (30 if header == 'Arquivo de Origem' else 23)
            sheet.column_dimensions[get_column_letter(col)].width = width
        sheet.row_dimensions[1].height = 34

    existing = {(str(sheet.cell(r, 1).value), str(sheet.cell(r, 2).value),
                 str(sheet.cell(r, 3).value)) for r in range(2, sheet.max_row + 1)}
    added = 0
    for path in [Path(p) for p in jsonl_paths]:
        if not path.exists():
            raise FileNotFoundError(f'Arquivo de resultados não encontrado: {path}')
        source = path.name
        with path.open(encoding='utf-8') as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f'JSON inválido em {path}, linha {line_number}: {exc}') from exc
                architecture = item.get('architecture')
                question_id = item.get('question_id')
                if architecture is None or question_id is None:
                    raise ValueError(f'Registro sem architecture/question_id em {path}, linha {line_number}')
                key = (source, str(architecture), str(question_id))
                if key in existing:
                    continue
                metrics = item.get('metrics') or {}
                row = [source, architecture, str(question_id), item.get('status'),
                       item.get('correct'), item.get('reference_answer'), item.get('prediction'),
                       item.get('timestamp_utc'), item.get('question'),
                       item.get('response_final'), item.get('error')]
                row.extend(metrics.get(metric_key) for _, metric_key in METRIC_COLUMNS)
                sheet.append([_cell_value(v) for v in row])
                sheet.cell(sheet.max_row, 10).alignment = Alignment(wrap_text=True, vertical='top')
                existing.add(key)
                added += 1
    if added or not excel_path.exists():
        excel_path.parent.mkdir(parents=True, exist_ok=True)
        workbook.save(excel_path)
    workbook.close()
    return added
