"""Собирает цифры для дашборда из расчётов проекта в reports/dashboard_data.json."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from ab_test import sample_size
from economics import max_cost, profit, segment_churn
from hypotheses import compare_churn
from risk_model import FLAGS, add_features, split

ROOT = Path(__file__).resolve().parents[1]
SUCCESS, VALUE, COST = 0.10, 6000, 200  # допущения из notebooks/03_retention_economics.ipynb


def main() -> None:
    with closing(sqlite3.connect(ROOT / "data" / "churn.db")) as conn:
        df = add_features(pd.read_sql("SELECT * FROM customers", conn))
    _, test = split(df)
    seg = segment_churn(test)
    churned = seg.churn * seg.clients

    signals = []
    for column, name in FLAGS.items():
        r = compare_churn(df, df[column] == 1, name)
        signals.append({"name": name, "with_pct": round(r["отток в группе, %"], 1),
                        "without_pct": round(r["отток у остальных, %"], 1)})

    by_flags = df.groupby("risk_flags").is_churned.agg(["size", "mean"])
    data = {
        "clients": len(df),
        "churned": int(df.is_churned.sum()),
        "churn_pct": round(100 * df.is_churned.mean(), 1),
        "signals": signals,
        "by_flags": [{"flags": int(k), "clients": int(v["size"]), "churn_pct": round(100 * v["mean"], 1)}
                     for k, v in by_flags.iterrows()],
        "test_clients": len(test),
        "segments": [{
            "name": str(k),
            "clients": int(seg.clients[k]),
            "clients_pct": round(100 * seg.clients[k] / len(test), 1),
            "churn_pct": round(100 * seg.churn[k], 1),
            "churned_share_pct": round(100 * churned[k] / churned.sum(), 1),
            "max_cost_rub": round(max_cost(seg.churn[k], SUCCESS, VALUE)),
            "profit_rub": round(profit(seg.churn[k], SUCCESS, VALUE, COST)),
        } for k in seg.index[::-1]],
        "assumptions": {"success_pct": 100 * SUCCESS, "value_rub": VALUE, "cost_rub": COST},
        "ab_test": {"per_group": sample_size(seg.churn["Высокий"], seg.churn["Высокий"] * SUCCESS),
                    "break_even_pp": round(100 * COST / VALUE, 2)},
    }
    out = ROOT / "reports" / "dashboard_data.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
