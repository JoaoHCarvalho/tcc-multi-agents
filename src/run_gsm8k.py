"""Executa questões GSM8K nas três arquiteturas existentes, sem alterar seus fluxos.

Uso (na raiz do projeto):
    python src/run_gsm8k.py --dataset data/gsm8k_test.jsonl --limit 2
    python src/run_gsm8k.py --dataset data/gsm8k_test.jsonl --limit 100

O dataset deve ser JSONL com campos 'question' e 'answer' (GSM8K test).
Os mesmos IDs selecionados são persistidos em --selection, para comparação pareada.
"""
import argparse
import csv
import json
import random
import re
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')

from architectures.centralized import ArquiteturaCentralizada
from architectures.decentralized import ArquiteturaDescentralizada
from architectures.hierarchical import ArquiteturaHierarquica

ARCHS = {
    'centralizada': ArquiteturaCentralizada,
    'descentralizada': ArquiteturaDescentralizada,
    'hierarquica': ArquiteturaHierarquica,
}

from gsm8k_evaluator import normalize_number, extract_gold, extract_prediction
from gsm8k_excel import sincronizar_jsonl_excel

def read_dataset(path):
    data = []
    with path.open(encoding='utf-8') as handle:
        for i, line in enumerate(handle):
            if not line.strip():
                continue
            obj = json.loads(line)
            if not {'question', 'answer'} <= obj.keys():
                raise ValueError(f'Linha {i + 1} sem question/answer')
            data.append({'id': str(obj.get('id', i)), 'question': obj['question'], 'answer': obj['answer']})
    return data


def load_selection(dataset, path, count, seed):
    by_id = {item['id']: item for item in dataset}
    if len(by_id) != len(dataset):
        raise ValueError('IDs duplicados no dataset')
    if path.exists():
        selected_ids = json.loads(path.read_text(encoding='utf-8'))['ids']
        if len(selected_ids) != count:
            raise ValueError(f'Seleção existente tem {len(selected_ids)} questões, mas --limit={count}. Use outro --selection para o piloto.')
        missing = set(selected_ids) - set(by_id)
        if missing:
            raise ValueError(f'IDs selecionados ausentes no dataset: {missing}')
    else:
        if count > len(dataset):
            raise ValueError('Número de questões excede o dataset')
        selected_ids = random.Random(seed).sample(list(by_id), count)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'seed': seed, 'ids': selected_ids}, indent=2), encoding='utf-8')
    return [by_id[i] for i in selected_ids]


def read_completed(path):
    completed = set()
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            if line.strip():
                item = json.loads(line)
                if item.get('status') == 'ok':
                    completed.add((item['architecture'], item['question_id']))
    return completed


def append_jsonl(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(record, ensure_ascii=False, default=str) + '\n')
        handle.flush()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--limit', type=int, default=100)
    parser.add_argument('--seed', type=int, default=2026)
    parser.add_argument('--selection', type=Path, default=ROOT / 'data' / 'gsm8k_selected_100.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'results' / 'gsm8k_results.jsonl')
    parser.add_argument('--architecture', choices=[*ARCHS, 'todas'], default='todas')
    parser.add_argument('--excel', type=Path, default=ROOT / 'results' / 'resultados.xlsx')
    args = parser.parse_args()

    dataset = read_dataset(args.dataset)
    selected = load_selection(dataset, args.selection, args.limit, args.seed)
    completed = read_completed(args.output)
    if args.output.exists():
        added = sincronizar_jsonl_excel([args.output], args.excel)
        print(f'Excel sincronizado: {added} registro(s) importado(s) de execuções anteriores.')
    names = list(ARCHS) if args.architecture == 'todas' else [args.architecture]
    for name in names:
        system = ARCHS[name]()
        for index, task in enumerate(selected, 1):
            key = (name, task['id'])
            if key in completed:
                print(f'Ignorando concluída: {name} {task["id"]}')
                continue
            print(f'[{name}] questão {index}/{len(selected)} id={task["id"]}', flush=True)
            # O texto de entrada é idêntico para as três arquiteturas.
            prompt = (f'Resolva o problema matemático abaixo. Apresente o raciocínio e '
                      f'encerre com uma linha no formato exato "Resposta final: NUMERO". '
                      f'Use apenas um número nessa linha, sem unidade.\n\n{task["question"]}')
            record = {
                'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                'architecture': name, 'question_id': task['id'],
                'question': task['question'], 'reference_answer': extract_gold(task['answer']),
                'status': 'error',
            }
            try:
                result = system.executar(prompt)
                response = result['resposta_final']
                prediction = extract_prediction(response)
                gold_num = normalize_number(record['reference_answer'])
                pred_num = normalize_number(prediction) if prediction is not None else None
                record.update({
                    'status': 'ok', 'prediction': prediction,
                    'correct': bool(pred_num is not None and gold_num is not None and pred_num == gold_num),
                    'response_final': response, 'metrics': result['metricas'],
                })
                print(f'  correto={record["correct"]}; resposta={prediction}', flush=True)
            except Exception as exc:
                record['error'] = repr(exc)
                record['traceback'] = traceback.format_exc()
                print(f'  ERRO: {exc}', file=sys.stderr, flush=True)
            append_jsonl(args.output, record)
            try:
                sincronizar_jsonl_excel([args.output], args.excel)
            except (OSError, PermissionError) as exc:
                print(f'  Aviso: não foi possível atualizar o Excel: {exc}. O JSONL está salvo; feche o Excel e execute a sincronização novamente.', file=sys.stderr)
            if record['status'] == 'ok':
                completed.add(key)


if __name__ == '__main__':
    main()
