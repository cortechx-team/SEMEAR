"""
Treinamento LightGBM para o projeto SEMEAR.

Entrada esperada:
- dados_treino_processados.parquet
- dados_teste_processados.parquet

Saidas geradas em artifacts/lightgbm/:
- lightgbm_model.joblib
- metrics.json
- feature_importance.csv
- pr_summary_lightgbm.md
- shap_values_sample.npy, quando shap estiver instalado e --skip-shap nao for usado

Uso rapido:
python treinamento_lightgbm.py --sample-size 200000

Uso completo:
python treinamento_lightgbm.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, early_stopping, log_evaluation
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split


TARGET_COLUMN = "is_active"
DEFAULT_PARAMS = {
    "objective": "binary",
    "boosting_type": "gbdt",
    "num_leaves": 64,
    "learning_rate": 0.05,
    "n_estimators": 2000,
    "min_child_samples": 100,
    "lambda_l1": 0.1,
    "lambda_l2": 1.0,
    "subsample": 0.8,
    "subsample_freq": 1,
    "colsample_bytree": 0.8,
    "class_weight": "balanced",
    "random_state": 42,
    "n_jobs": -1,
}


def load_and_validate(train_path: Path, test_path: Path) -> Tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    if not train_path.exists():
        raise FileNotFoundError(f"Arquivo de treino nao encontrado: {train_path}")
    if not test_path.exists():
        raise FileNotFoundError(f"Arquivo de teste nao encontrado: {test_path}")

    train_df = pd.read_parquet(train_path)
    test_df = pd.read_parquet(test_path)

    for name, df in [("treino", train_df), ("teste", test_df)]:
        if TARGET_COLUMN not in df.columns:
            raise ValueError(f"Coluna target '{TARGET_COLUMN}' ausente no arquivo de {name}.")
        if df.empty:
            raise ValueError(f"Arquivo de {name} esta vazio.")
        if df[TARGET_COLUMN].isna().any():
            raise ValueError(f"Arquivo de {name} possui valores nulos no target.")

    train_features = [c for c in train_df.columns if c != TARGET_COLUMN]
    test_features = [c for c in test_df.columns if c != TARGET_COLUMN]
    if train_features != test_features:
        raise ValueError(
            "As features de treino e teste nao batem. "
            f"Treino: {train_features}; Teste: {test_features}"
        )

    X_train = train_df[train_features]
    y_train = train_df[TARGET_COLUMN].astype(int)
    X_test = test_df[test_features]
    y_test = test_df[TARGET_COLUMN].astype(int)

    if not set(y_train.unique()).issubset({0, 1}):
        raise ValueError("Este script espera classificacao binaria com target 0/1.")

    return X_train, y_train, X_test, y_test


def maybe_sample(
    X: pd.DataFrame,
    y: pd.Series,
    sample_size: int | None,
    random_state: int,
) -> Tuple[pd.DataFrame, pd.Series]:
    if sample_size is None or sample_size <= 0 or sample_size >= len(X):
        return X, y

    sampled, _, sampled_y, _ = train_test_split(
        X,
        y,
        train_size=sample_size,
        random_state=random_state,
        stratify=y,
    )
    return sampled.reset_index(drop=True), sampled_y.reset_index(drop=True)


def classification_metrics(y_true: pd.Series, y_proba: np.ndarray, threshold: float = 0.5) -> Dict[str, object]:
    y_pred = (y_proba >= threshold).astype(int)
    return {
        "roc_auc": float(roc_auc_score(y_true, y_proba)),
        "average_precision": float(average_precision_score(y_true, y_proba)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        "classification_report": classification_report(y_true, y_pred, zero_division=0, output_dict=True),
    }


def run_cross_validation(
    X: pd.DataFrame,
    y: pd.Series,
    params: Dict[str, object],
    folds: int,
    early_stopping_rounds: int,
) -> List[Dict[str, object]]:
    cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    results: List[Dict[str, object]] = []

    for fold, (train_idx, valid_idx) in enumerate(cv.split(X, y), start=1):
        X_tr, X_val = X.iloc[train_idx], X.iloc[valid_idx]
        y_tr, y_val = y.iloc[train_idx], y.iloc[valid_idx]

        model = LGBMClassifier(**params)
        model.fit(
            X_tr,
            y_tr,
            eval_set=[(X_val, y_val)],
            eval_metric="auc",
            callbacks=[early_stopping(early_stopping_rounds, verbose=False), log_evaluation(period=0)],
        )

        y_val_proba = model.predict_proba(X_val)[:, 1]
        fold_metrics = classification_metrics(y_val, y_val_proba)
        fold_metrics["fold"] = fold
        fold_metrics["best_iteration"] = int(model.best_iteration_ or params["n_estimators"])
        results.append(fold_metrics)
        print(
            f"Fold {fold}: "
            f"AUC={fold_metrics['roc_auc']:.4f}, "
            f"AP={fold_metrics['average_precision']:.4f}, "
            f"F1={fold_metrics['f1']:.4f}, "
            f"best_iteration={fold_metrics['best_iteration']}"
        )

    return results


def train_final_model(
    X: pd.DataFrame,
    y: pd.Series,
    params: Dict[str, object],
    early_stopping_rounds: int,
) -> LGBMClassifier:
    X_tr, X_val, y_tr, y_val = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )
    model = LGBMClassifier(**params)
    model.fit(
        X_tr,
        y_tr,
        eval_set=[(X_val, y_val)],
        eval_metric="auc",
        callbacks=[early_stopping(early_stopping_rounds, verbose=False), log_evaluation(period=100)],
    )
    return model


def save_feature_importance(model: LGBMClassifier, feature_names: List[str], output_path: Path) -> None:
    importance = pd.DataFrame(
        {
            "feature": feature_names,
            "importance_split": model.booster_.feature_importance(importance_type="split"),
            "importance_gain": model.booster_.feature_importance(importance_type="gain"),
        }
    ).sort_values("importance_gain", ascending=False)
    importance.to_csv(output_path, index=False)


def try_save_shap_values(model: LGBMClassifier, X: pd.DataFrame, output_dir: Path, sample_rows: int) -> str:
    try:
        import shap

        shap_sample = X.sample(n=min(sample_rows, len(X)), random_state=42)
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(shap_sample)
        np.save(output_dir / "shap_values_sample.npy", shap_values)
        shap_sample.to_parquet(output_dir / "shap_sample.parquet", index=False)
        return "SHAP values gerados com sucesso."
    except Exception as exc:  # pragma: no cover
        return f"SHAP nao foi gerado: {exc}"


def write_pr_summary(metrics: Dict[str, object], cv_results: List[Dict[str, object]], output_path: Path) -> None:
    cv_auc = [r["roc_auc"] for r in cv_results]
    cv_ap = [r["average_precision"] for r in cv_results]
    cv_f1 = [r["f1"] for r in cv_results]

    summary = f"""# Resultado LightGBM - SEMEAR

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
- AUC medio: {np.mean(cv_auc):.4f} +/- {np.std(cv_auc):.4f}
- Average precision medio: {np.mean(cv_ap):.4f} +/- {np.std(cv_ap):.4f}
- F1 medio: {np.mean(cv_f1):.4f} +/- {np.std(cv_f1):.4f}

## Teste final
- ROC AUC: {metrics['roc_auc']:.4f}
- Average precision: {metrics['average_precision']:.4f}
- Accuracy: {metrics['accuracy']:.4f}
- Precision: {metrics['precision']:.4f}
- Recall: {metrics['recall']:.4f}
- F1: {metrics['f1']:.4f}
- Confusion matrix: {metrics['confusion_matrix']}

## Artefatos
- Modelo salvo em `artifacts/lightgbm/lightgbm_model.joblib`
- Feature importance salva em `artifacts/lightgbm/feature_importance.csv`
- Metricas salvas em `artifacts/lightgbm/metrics.json`

## Comparacao com XGBoost
Preencher no PR com os resultados do modelo XGBoost equivalente. Neste zip nao foi encontrada implementacao de XGBoost.
"""
    output_path.write_text(summary, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-path", default="dados_treino_processados.parquet")
    parser.add_argument("--test-path", default="dados_teste_processados.parquet")
    parser.add_argument("--output-dir", default="artifacts/lightgbm")
    parser.add_argument("--folds", type=int, default=3)
    parser.add_argument("--early-stopping-rounds", type=int, default=100)
    parser.add_argument("--sample-size", type=int, default=0, help="Use >0 para teste rapido sem treinar na base toda.")
    parser.add_argument("--skip-shap", action="store_true")
    parser.add_argument("--shap-sample-rows", type=int, default=5000)
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    X_train, y_train, X_test, y_test = load_and_validate(Path(args.train_path), Path(args.test_path))
    X_model, y_model = maybe_sample(X_train, y_train, args.sample_size, random_state=42)

    print(f"Treino carregado: X={X_train.shape}, y={y_train.shape}")
    print(f"Teste carregado: X={X_test.shape}, y={y_test.shape}")
    print(f"Treino usado no modelo: X={X_model.shape}, y={y_model.shape}")
    print(f"Distribuicao target treino: {y_model.value_counts(normalize=True).to_dict()}")

    params = DEFAULT_PARAMS.copy()

    cv_results = run_cross_validation(
        X_model,
        y_model,
        params=params,
        folds=args.folds,
        early_stopping_rounds=args.early_stopping_rounds,
    )

    final_model = train_final_model(
        X_model,
        y_model,
        params=params,
        early_stopping_rounds=args.early_stopping_rounds,
    )

    y_test_proba = final_model.predict_proba(X_test)[:, 1]
    test_metrics = classification_metrics(y_test, y_test_proba)

    joblib.dump(final_model, output_dir / "lightgbm_model.joblib")
    save_feature_importance(final_model, list(X_train.columns), output_dir / "feature_importance.csv")

    shap_status = "SHAP ignorado por parametro --skip-shap."
    if not args.skip_shap:
        shap_status = try_save_shap_values(final_model, X_test, output_dir, args.shap_sample_rows)

    all_metrics = {
        "params": params,
        "train_shape": list(X_train.shape),
        "test_shape": list(X_test.shape),
        "model_train_shape": list(X_model.shape),
        "cv_results": cv_results,
        "test_metrics": test_metrics,
        "best_iteration": int(final_model.best_iteration_ or params["n_estimators"]),
        "shap_status": shap_status,
    }
    (output_dir / "metrics.json").write_text(json.dumps(all_metrics, indent=2), encoding="utf-8")
    write_pr_summary(test_metrics, cv_results, output_dir / "pr_summary_lightgbm.md")

    print("\nTreinamento finalizado.")
    print(f"Metricas de teste: AUC={test_metrics['roc_auc']:.4f}, AP={test_metrics['average_precision']:.4f}, F1={test_metrics['f1']:.4f}")
    print(f"Modelo e artefatos salvos em: {output_dir}")
    print(shap_status)


if __name__ == "__main__":
    main()
