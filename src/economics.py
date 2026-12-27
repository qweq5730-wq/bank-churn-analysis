"""Экономика удержания: окупаемость предложения по сегментам риска.

Прибыль на одного клиента, получившего предложение:
    отток * успешность * ценность - стоимость
Успешность: доля собиравшихся уйти, кто остался именно благодаря предложению.
"""
import pandas as pd
from statsmodels.stats.proportion import proportion_confint


def segment_churn(df: pd.DataFrame) -> pd.DataFrame:
    """Отток по сегментам с 95% интервалом Уилсона."""
    g = df.groupby("segment", observed=True).is_churned.agg(["size", "sum"])
    low, high = proportion_confint(g["sum"], g["size"], method="wilson")
    return pd.DataFrame({"clients": g["size"], "churn": g["sum"] / g["size"], "low": low, "high": high})


def max_cost(churn, success: float, value: float):
    """Предельная стоимость предложения на клиента, при которой прибыль равна нулю."""
    return churn * success * value


def profit(churn, success: float, value: float, cost: float):
    return max_cost(churn, success, value) - cost


def min_success(churn, value: float, cost: float):
    """Минимальная успешность, при которой предложение окупается."""
    return cost / (churn * value)
