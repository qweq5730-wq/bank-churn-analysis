"""Статистические тесты для сравнения ушедших и оставшихся клиентов."""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import confint_proportions_2indep


def compare_churn(df: pd.DataFrame, mask: pd.Series, name: str) -> dict:
    """Доля ушедших в группе mask против остальных: хи-квадрат и разница долей с 95% ДИ."""
    a, b = df.loc[mask, "is_churned"], df.loc[~mask, "is_churned"]
    table = [[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]]
    chi2, p, _, _ = stats.chi2_contingency(table, correction=False)
    low, high = confint_proportions_2indep(a.sum(), len(a), b.sum(), len(b), method="newcomb")
    return {
        "гипотеза": name,
        "клиентов в группе": len(a),
        "отток в группе, %": 100 * a.mean(),
        "отток у остальных, %": 100 * b.mean(),
        "разница, п.п.": 100 * (a.mean() - b.mean()),
        "ДИ от": 100 * low,
        "ДИ до": 100 * high,
        "V Крамера": np.sqrt(chi2 / len(df)),
        "p": p,
    }


def compare_values(df: pd.DataFrame, column: str, name: str) -> dict:
    """Распределение признака у ушедших и оставшихся: критерий Манна-Уитни."""
    gone, stayed = df.loc[df.is_churned == 1, column], df.loc[df.is_churned == 0, column]
    u, p = stats.mannwhitneyu(gone, stayed, alternative="two-sided")
    return {
        "гипотеза": name,
        "медиана, ушли": gone.median(),
        "медиана, остались": stayed.median(),
        # Вероятность, что у случайного ушедшего значение выше, чем у оставшегося; 0.5 = разницы нет
        "P(ушедший > оставшийся)": u / (len(gone) * len(stayed)),
        "p": p,
    }


def add_holm(*tables: pd.DataFrame) -> list[pd.DataFrame]:
    """Поправка Холма сразу на все гипотезы из всех таблиц."""
    adjusted = multipletests(np.concatenate([t["p"] for t in tables]), method="holm")[1]
    result, start = [], 0
    for t in tables:
        result.append(t.assign(**{"p (Холм)": adjusted[start:start + len(t)]}))
        start += len(t)
    return result
