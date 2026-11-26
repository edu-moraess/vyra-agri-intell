# Governança de dados

Todo dataset deve registrar origem, licença, versão, checksum, campanha, sensor, cultura, localidade, resolução, anotações, splits e limitações. O original deve ser preservado e transformações devem ser reproduzíveis.

## Fonte do primeiro experimento real — L3

O experimento inicial de detecção de plantas de milho selecionou o dataset Maize Seedlings / Bumbaca, [Zenodo record 15235602](https://zenodo.org/records/15235602), DOI `10.5281/zenodo.15235602`. A licença registrada para esta fonte é **CC BY 4.0**; qualquer redistribuição deve manter atribuição e aviso de licença.

A adoção desta fonte é específica ao registro e aos artefatos auditados. Não implica aprovação de outras distribuições derivadas, datasets ou pesos de modelo.

### Integridade e proveniência verificadas

- Três ortomosaicos GeoTIFF, quatro bandas (RGB + alpha), CRS EPSG:32632.
- Três shapefiles de ground truth, com 61.251, 30.547 e 55.374 feições.
- Associação espacial primária 1:1: cada GT apresentou 100% de cobertura/interseção com seu ortomosaico correspondente.
- O atributo `score` não foi tratado como classe; a taxonomia do primeiro experimento contém somente `maize_plant`.
- Os arquivos originais permanecem preservados no Google Drive do projeto.

### Materialização e controle de alterações

O dataset materializado é armazenado no Google Drive, não neste repositório. O conjunto validado contém 88 tiles (61 treino, 13 validação e 14 teste independente) e 15.497 anotações após a exclusão auditada de quatro caixas com largura zero. A cópia original materializada foi preservada; as quatro caixas degeneradas não receberam dimensões artificiais.

Imagens originais, ortomosaicos, shapefiles, tiles, labels, pesos, credenciais e artefatos grandes não devem ser adicionados ao Git. O repositório mantém somente documentação e código versionável; manifests e evidências operacionais ficam no armazenamento de artefatos do projeto.

O treinamento YOLO11n ainda não ocorreu: o runtime Colab não disponibilizou GPU CUDA. Não existem métricas de modelo a reportar. Consulte [L3_EXPERIMENT_PROGRESS.md](L3_EXPERIMENT_PROGRESS.md).

## Dataset MSDD

O MSDD continua **BLOCKED**. A distribuição candidata declara licença `unknown`; direitos de redistribuição, uso comercial, atribuição e equivalência da conversão Parquet não foram comprovados. Não baixar, adotar ou redistribuir esse dataset enquanto o bloqueio permanecer.

## Regras gerais

- Registrar origem, versão, licença e checksum dos arquivos usados.
- Preservar fontes originais e registrar cada transformação.
- Manter ground truth, predições e medições derivadas separados.
- Não inferir classes a partir de atributos não documentados.
- Manter splits por unidade espacial/de aquisição para reduzir leakage.
- Não reportar desempenho sem protocolo reproduzível e ground truth auditado.
- Verificar separadamente a licença e os termos dos pesos de qualquer modelo pré-treinado.
