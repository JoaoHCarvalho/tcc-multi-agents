"""Importa resultados JSONL já existentes para a aba GSM8K da planilha."""
import argparse
from pathlib import Path
from gsm8k_excel import sincronizar_jsonl_excel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('jsonl', nargs='+', type=Path)
    parser.add_argument('--excel', type=Path, default=Path('results/resultados.xlsx'))
    args = parser.parse_args()
    added = sincronizar_jsonl_excel(args.jsonl, args.excel)
    print(f'{added} execução(ões) adicionada(s) a {args.excel} (aba GSM8K).')


if __name__ == '__main__':
    main()
