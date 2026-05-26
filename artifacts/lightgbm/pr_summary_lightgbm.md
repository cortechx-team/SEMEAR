# Resultado LightGBM - SEMEAR

## Arquivos usados
- `dados_treino_processados.parquet`
- `dados_teste_processados.parquet`

## Modelo
Foi treinado um `LGBMClassifier` para predizer `is_active`.

Hiperparametros principais:
- `num_leaves=64`
- `learning_rate=0.05`
- `n_estimators=2000`
- `min_child_samples=100`
- `lambda_l1=0.1`
- `lambda_l2=1.0`
- `class_weight='balanced'`

## Validacao cruzada
- AUC medio: 0.9981 +/- 0.0000
- Average precision medio: 0.9999 +/- 0.0000
- F1 medio: 0.9906 +/- 0.0002

## Teste final
- ROC AUC: 0.9981
- Average precision: 0.9999
- Accuracy: 0.9822
- Precision: 0.9995
- Recall: 0.9819
- F1: 0.9906
- Confusion matrix: [[156427, 1785], [65528, 3561429]]

## Artefatos
- Modelo salvo em `artifacts/lightgbm/lightgbm_model.joblib`
- Feature importance salva em `artifacts/lightgbm/feature_importance.csv`
- Metricas salvas em `artifacts/lightgbm/metrics.json`

## Comparacao com XGBoost
Preencher no PR com os resultados do modelo XGBoost equivalente. Neste zip nao foi encontrada implementacao de XGBoost.
