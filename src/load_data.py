"""Загрузка BankChurners.csv в SQLite (таблица customers)."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CSV_PATH = DATA_DIR / "BankChurners.csv"
DB_PATH = DATA_DIR / "churn.db"


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    # Столбцы Naive_Bayes_* содержат результат чужой модели: это утечка целевой переменной
    leaked = [c for c in df.columns if c.startswith("Naive_Bayes")]
    df = df.drop(columns=leaked)
    df.columns = df.columns.str.lower()

    unexpected = set(df["attrition_flag"]) - {"Existing Customer", "Attrited Customer"}
    if unexpected:
        raise ValueError(f"Неожиданные значения attrition_flag: {unexpected}")
    df["is_churned"] = (df["attrition_flag"] == "Attrited Customer").astype(int)

    if df["clientnum"].duplicated().any():
        raise ValueError("Найдены повторяющиеся clientnum")
    return df


def main() -> None:
    if not CSV_PATH.exists():
        raise SystemExit(f"Нет файла {CSV_PATH}. Инструкция: data/README.md")
    df = prepare(pd.read_csv(CSV_PATH))
    with closing(sqlite3.connect(DB_PATH)) as conn:
        df.to_sql("customers", conn, if_exists="replace", index=False)
    print(f"Загружено строк: {len(df)}, столбцов: {df.shape[1]}, отток: {df['is_churned'].mean():.1%}")


if __name__ == "__main__":
    main()
