import pandas as pd
from pathlib import Path

pasta = Path("dados")            # pasta onde estão os 8 CSVs
arquivos = sorted(pasta.glob("*.csv"))

def ler(arq):
    # tenta combinações comuns de separador/encoding dos dados abertos brasileiros
    for enc in ("utf-8", "latin-1"):
        for sep in (";", ","):
            try:
                df = pd.read_csv(arq, sep=sep, encoding=enc, low_memory=False)
                if df.shape[1] > 1:      # separador certo gera mais de 1 coluna
                    return df
            except Exception:
                continue
    raise ValueError(f"Não consegui ler {arq.name}")

dfs = []
for arq in arquivos:
    df = ler(arq)
    df.insert(0, "semestre_letivo", arq.stem.split("-")[1])   # "matriculas-2022.1" -> "2022.1" na coluna 0
    print(arq.name, df.shape)
    dfs.append(df)

'''# confere se as colunas são iguais entre os arquivos
colunas_ref = set(dfs[0].columns)
for arq, df in zip(arquivos, dfs):
    dif = set(df.columns) ^ colunas_ref
    if dif:
        print(f"⚠ {arq.name} tem colunas diferentes: {dif}")'''

base = pd.concat(dfs, ignore_index=True)
print("Total:", base.shape)

base.to_csv("ufrn_consolidado.csv", index=False, sep=";", encoding="utf-8")