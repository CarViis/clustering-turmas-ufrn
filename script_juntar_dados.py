from pathlib import Path
import re
import pandas as pd

PASTA_DADOS = Path("dados")

def juntar_arquivos(padrao: str, arquivo_saida: str, extrair_semestre: bool = False):
    arquivos = sorted(PASTA_DADOS.glob(padrao))
    if not arquivos:
        print(f"Nenhum arquivo encontrado para: {padrao}")
        return

    dfs = []
    for arq in arquivos:
        df = pd.read_csv(arq, sep=";", low_memory=False)
        if extrair_semestre:
            match = re.search(r"(20\d{2})[.-]([12])", arq.stem)
            if not match:
                print(f"Ignorado (sem semestre no nome): {arq.name}")
                continue
            df.insert(0, "semestre_letivo", f"{match.group(1)}.{match.group(2)}")
        dfs.append(df)
        print(f"Lido: {arq.name} ({len(df):,} linhas)")

    if dfs:
        df_final = pd.concat(dfs, ignore_index=True)
        df_final.to_csv(arquivo_saida, sep=";", index=False)
        print(f"Salvo: {arquivo_saida} ({len(df_final):,} linhas)\n")

if __name__ == "__main__":
    juntar_arquivos("turmas*.csv", "turmas_ufrn.csv", extrair_semestre=True)
    juntar_arquivos("componentes*.csv", "componentes_ufrn.csv", extrair_semestre=False)