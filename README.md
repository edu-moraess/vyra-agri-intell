# ARQTECH AGRI INTELLIGENCE

Fundação de engenharia para uma plataforma modular de inteligência agrícola, sob a identidade ArqTech Labs. O primeiro domínio experimental é **Crop Intelligence — Planting Quality & Emergence Monitoring**.

## Objetivo

Transformar imagens e ortofotos agrícolas em evidências visuais e espaciais rastreáveis para apoiar a análise da qualidade do plantio: detecção de plântulas/plantas, reconstrução de linhas, espaçamento e identificação de lacunas visuais. Interpretações agronômicas e recomendações exigem validação própria e não são inferidas automaticamente.

## Estado do projeto

| Fase | Escopo | Estado |
|---|---|---|
| 0 — Foundation & Governance | Arquitetura, contratos, governança e validação estrutural | Concluída e integrada |
| 1 — Data Engine | Proveniência, licenças, inventário, manifestos, auditoria de anotações, leakage e contratos espaciais | Concluída e integrada |
| 2 — Crop Vision Engine | Contratos, Image I/O, tiling, detector adapter, pós-processamento e avaliação | 2.0–2.3 integradas; 2.4 em implementação |
| 2.5 — Primeiro experimento real | Dados reais, seleção espacial, ground truth e materialização | Dataset preparado e auditado; treinamento bloqueado por indisponibilidade de GPU |
| 3 — Spatial Intelligence | Reconstrução de linhas, geometria, coordenadas, distâncias e mapas georreferenciados | Planejada |
| 4 — Agricultural Analytics | Estande, densidade, espaçamento, falhas observadas e indicadores agronômicos validados | Planejada |
| 5 — Operational Interface | Ingestão operacional, visualização, mapas, comparação de levantamentos e relatórios | Planejada |

### Estado detalhado do primeiro experimento real

- Fonte: Maize Seedlings / Bumbaca, [Zenodo 15235602](https://zenodo.org/records/15235602), DOI `10.5281/zenodo.15235602`, licença registrada para o experimento: CC BY 4.0.
- Três ortomosaicos e três camadas de ground truth foram inspecionados; CRS EPSG:32632; associação espacial primária entre cada GT e seu ortomosaico: 100%.
- Protocolo: blocos espaciais de 20 m, tiles de 1024 × 1024 px, guard band de 5,12 m e splits espaciais.
- Dataset no Drive: 88 tiles — 61 treino, 13 validação e 14 teste independente.
- Após auditoria geométrica, quatro caixas com largura zero foram excluídas sem correção artificial; 15.497 anotações válidas foram mantidas.
- **Treinamento YOLO11n ainda não executado:** o runtime Colab disponível não oferece GPU CUDA.
- Não há métricas de modelo publicadas. O split de teste permanece reservado para avaliação independente.

O registro detalhado, incluindo gates, contagens, limitações e próximos passos, está em [L3 Experiment Progress](docs/L3_EXPERIMENT_PROGRESS.md).

### Estado detalhado da Fase 2

- 2.0 — Perception Contracts: integrada.
- 2.1 — Image I/O + Tiling: integrada.
- 2.2 — Detector Adapter: integrada.
- 2.3 — Image-space Postprocessing: integrada.
- 2.4 — Evaluation Framework: em implementação; manter distinção entre validação de software e desempenho real.
- 2.5 — Primeiro experimento real: dataset preparado e auditado; treinamento e avaliação independente pendentes de ambiente com GPU.

## Princípios

- Separar observações, predições, medições derivadas, estimativas estatísticas, interpretações agronômicas e recomendações.
- Preservar proveniência, método, incerteza e referência espacial.
- Nunca converter pixels em distância física sem escala ou transformação válida.
- Tratar lacunas visuais como evidência para investigação, não como falha agronômica confirmada.
- Manter contratos independentes de YOLO, SAHI, sensor, cultura ou dataset.
- Não declarar desempenho sem dados licenciados, ground truth auditado e protocolo reproduzível.
- Manter o conjunto de teste independente fora de treinamento e seleção de checkpoint.

## Governança de dados

O primeiro experimento real utiliza a fonte Zenodo 15235602 registrada sob CC BY 4.0; atribuição e aviso de licença devem ser preservados em qualquer redistribuição. Os arquivos-fonte originais e o dataset materializado permanecem no Google Drive do projeto. Imagens, shapefiles, tiles, labels, pesos e credenciais não são armazenados neste repositório.

O MSDD permanece **BLOCKED** e não foi adotado. A aprovação de uma fonte não se transfere automaticamente para outras distribuições ou artefatos. Cada fonte e cada peso de modelo exigem verificação de proveniência, licença e direitos aplicáveis.

## Documentação principal

- [Arquitetura](docs/ARCHITECTURE.md)
- [Governança de dados](docs/DATA_GOVERNANCE.md)
- [Roadmap](docs/ROADMAP.md)
- [Plano técnico da Fase 2 — Crop Vision Engine](docs/PHASE_2_VISION_PLAN.md)
- [Auditoria histórica de prontidão da Fase 2](docs/PHASE_2_READINESS_AUDIT.md)
- [Revisão arquitetural](docs/ARCHITECTURE_REVIEW.md)
- [Registro de progresso do experimento L3](docs/L3_EXPERIMENT_PROGRESS.md)

## Validação manual

O projeto adota validação manual no Colab. Não adicionar GitHub Actions.

Comandos documentados na base atual:

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 scripts/validate_environment.py
PYTHONPATH=src python3 scripts/audit_dataset.py --help
```

Execute os comandos no SHA/branch em avaliação e registre as saídas. Não declarar aprovação com base apenas em documentação ou execução anterior.
