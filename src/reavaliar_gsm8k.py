import argparse
import json
from pathlib import Path
from gsm8k_evaluator import extract_prediction, normalize_number

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        raise ValueError('Use arquivo de saída diferente para preservar o original.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.input.open(encoding='utf-8') as src, args.output.open('w', encoding='utf-8') as dst:
        for line in src:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get('status') == 'ok':
                pred = extract_prediction(rec.get('response_final', ''))
                gold = normalize_number(rec.get('reference_answer', ''))
                value = normalize_number(pred) if pred is not None else None
                rec['prediction'] = pred
                rec['correct'] = bool(value is not None and gold is not None and value == gold)
                print(rec['architecture'], rec['question_id'], pred, rec['correct'])
            dst.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
if __name__ == '__main__':
    main()
