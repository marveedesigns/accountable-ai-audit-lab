import hashlib
import io
from pathlib import Path
import urllib.request
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://archive.ics.uci.edu/static/public/522/south+german+credit.zip'
ARCHIVE_SHA = '0b40d40eb7321693d559e247a556f88a6cc8df8489c3cb2ae084db7592584551'
DATA_SHA = '5f363343f356ca38a0236baab849e472846399b2176ccc5bd686483dd8a7562f'
RAW_NAMES = 'laufkont laufzeit moral verw hoehe sparkont beszeit rate famges buerge wohnzeit verm alter weitkred wohn bishkred beruf pers telef gastarb kredit'.split()
NAMES = 'status duration credit_history purpose amount savings employment_duration installment_rate personal_status_sex other_debtors present_residence property age other_installment_plans housing number_credits job people_liable telephone foreign_worker credit_risk'.split()
NUMERIC = ['duration', 'amount', 'age']
# Code ranges follow the accompanying official codetable.txt; no sex reconstruction.
CODES = dict(zip([n for n in NAMES if n not in NUMERIC], [range(1,5),range(5),range(11),range(1,6),range(1,6),range(1,5),range(1,5),range(1,4),range(1,5),range(1,5),range(1,4),range(1,4),range(1,5),range(1,5),range(1,3),range(1,3),range(1,3),range(2)]))
CATEGORICAL = [n for n in CODES if n != 'credit_risk']

def sha(data):
    return hashlib.sha256(data).hexdigest()

def acquire():
    folder = ROOT / 'data/raw'
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder / 'source.zip'
    if not archive.exists():
        with urllib.request.urlopen(URL, timeout=60) as response:
            archive.write_bytes(response.read())
    if sha(archive.read_bytes()) != ARCHIVE_SHA:
        raise ValueError('Official archive checksum changed; review provenance before use')
    with zipfile.ZipFile(io.BytesIO(archive.read_bytes())) as z:
        for name in ['SouthGermanCredit.asc', 'codetable.txt', 'read_SouthGermanCredit.R']:
            (folder / name).write_bytes(z.read(name))
    content = (folder / 'SouthGermanCredit.asc').read_bytes()
    if sha(content) != DATA_SHA:
        raise ValueError('Data checksum mismatch')
    return folder / 'SouthGermanCredit.asc'

def validate(df, expected_rows=None):
    if list(df.columns) != NAMES:
        raise ValueError('Unexpected columns/order')
    if expected_rows is not None and len(df) != expected_rows:
        raise ValueError('Unexpected row count')
    if df.isna().any().any():
        raise ValueError('Missing values')
    for col in NAMES:
        if not pd.api.types.is_integer_dtype(df[col]):
            raise ValueError(f'Non-integer values: {col}')
    for col, levels in CODES.items():
        if not df[col].isin(levels).all():
            raise ValueError(f'Invalid code: {col}')
    for col, low, high in [('duration',1,120), ('amount',1,100000), ('age',18,100)]:
        if not df[col].between(low, high).all():
            raise ValueError(f'Implausible range: {col}')
    return df

def load():
    df = pd.read_csv(acquire(), sep=r'\s+')
    if list(df.columns) != RAW_NAMES:
        raise ValueError('Official source schema changed')
    df.columns = NAMES
    validate(df, 1000)
    if df.credit_risk.value_counts().to_dict() != {1:700, 0:300}:
        raise ValueError('Unexpected benchmark target counts')
    return df

def bad_target(df):
    return (df.credit_risk == 0).astype(int)
