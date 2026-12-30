

import pandas as pd
caminho_versao_modelo = "modelo/versao_modelo.csv"


meu_df = pd.read_csv(caminho_versao_modelo, index_col=0, sep=",")["n_jogos"][0]
print(meu_df)