import re
# Reconhece Markdown e frases conclusivas, sem capturar cálculos intermediários.
FINAL_PATTERN = re.compile(
    r'(?:resposta\s+final|final\s+answer)\s*(?:\*{0,2})\s*[:=]\s*(?:\*{0,2})\s*([-+]?\d[\d.,]*)',
    re.I,
)
CONCLUSION_PATTERN = re.compile(
    r'(?:portanto|logo|assim|conclu[ií]mos\s+que)[^\n]{0,120}?'
    r'(?:resposta\s+final\s+(?:[ée]\s*)?|(?:[ée]\s*))'
    r'\*{0,2}([-+]?\d[\d.,]*)\*{0,2}(?!\d)',
    re.I,
)
BARE_FINAL_PATTERN = re.compile(r'^\s*\*{0,2}([-+]?\d[\d.,]*)\*{0,2}\s*[.!]?\s*$', re.I)

def normalize_number(value):
    value = str(value).strip().replace(' ', '')
    if not re.fullmatch(r'[-+]?\d[\d.,]*', value):
        return None
    if ',' in value and '.' in value:
        value = value.replace(',', '') if value.rfind('.') > value.rfind(',') else value.replace('.', '').replace(',', '.')
    elif ',' in value:
        left, right = value.rsplit(',', 1)
        value = value.replace(',', '') if len(right) == 3 else value.replace(',', '.')
    elif '.' in value and len(value.rsplit('.', 1)[1]) == 3:
        # GSM8K costuma usar 1,000; para ponto isolado não presumimos milhar.
        pass
    try:
        from decimal import Decimal
        return Decimal(value)
    except Exception:
        return None


def extract_gold(answer):
    match = re.search(r'####\s*([-+]?\d[\d.,]*)', answer)
    if not match:
        raise ValueError('Resposta de referência sem marcador ####')
    return match.group(1)


def extract_prediction(text):
    # 1. Marcador explícito, mesmo quando envolto em **negrito**.
    matches = FINAL_PATTERN.findall(text)
    if matches:
        return matches[-1].rstrip('.,')
    # 2. Resposta no formato oficial do GSM8K.
    matches = re.findall(r'####\s*([-+]?\d[\d.,]*)', text)
    if matches:
        return matches[-1].rstrip('.,')
    # 3. Conclusão explícita, como "Portanto, a resposta final é **2**".
    matches = CONCLUSION_PATTERN.findall(text)
    if matches:
        return matches[-1].rstrip('.,')
    # 4. Última linha contendo somente um número (com Markdown opcional).
    for line in reversed(text.strip().splitlines()):
        if not line.strip():
            continue
        match = BARE_FINAL_PATTERN.fullmatch(line)
        if match:
            return match.group(1).rstrip('.,')
        break
    return None

