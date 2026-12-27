"""Признаки риска, сегменты и оценка моделей оттока."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata

FLAGS = {
    "no_debt": "Нет переносимого долга",
    "few_products": "1-2 продукта",
    "many_contacts": "3+ обращения",
    "inactive": "3+ месяца без активности",
}


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.assign(
        no_debt=(df.total_revolving_bal == 0).astype(int),
        few_products=(df.total_relationship_count <= 2).astype(int),
        many_contacts=(df.contacts_count_12_mon >= 3).astype(int),
        inactive=(df.months_inactive_12_mon >= 3).astype(int),
        female=(df.gender == "F").astype(int),
        age_10=df.customer_age / 10,
        log_limit=np.log(df.credit_limit),
    )
    df["risk_flags"] = df[list(FLAGS)].sum(axis=1)
    df["segment"] = pd.cut(df.risk_flags, [-1, 1, 2, 4], labels=["Низкий", "Средний", "Высокий"])
    return df


def split(df: pd.DataFrame, test_size: float = 0.3, seed: int = 42):
    """Обучающая и тестовая выборки с одинаковой долей ушедших."""
    test = df.groupby("is_churned").sample(frac=test_size, random_state=seed)
    return df.drop(test.index), test


def roc_auc(y: np.ndarray, score: np.ndarray) -> float:
    """Вероятность, что ушедший получил оценку выше оставшегося (ничья = 0.5)."""
    n1 = y.sum()
    n0 = len(y) - n1
    return (rankdata(score)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def evaluate(y: pd.Series, score, top_n: int, n_boot: int = 500, seed: int = 42) -> dict:
    """ROC-AUC с 95% бутстреп-ДИ и качество на top_n клиентах с наибольшим риском."""
    y, score = np.asarray(y), np.asarray(score, dtype=float)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        i = rng.integers(0, len(y), len(y))
        boots.append(roc_auc(y[i], score[i]))
    # Случайный порядок внутри одинаковых оценок, чтобы порядок строк не влиял на результат
    top = np.lexsort((rng.random(len(y)), -score))[:top_n]
    return {
        "ROC-AUC": roc_auc(y, score),
        "ДИ от": np.quantile(boots, 0.025),
        "ДИ до": np.quantile(boots, 0.975),
        "отток в топе, %": 100 * y[top].mean(),
        "найдено ушедших, %": 100 * y[top].sum() / y.sum(),
    }
