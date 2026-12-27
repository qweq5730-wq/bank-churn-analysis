"""Выполняет запросы из sql/ и сохраняет результаты в reports/sql_results.md."""
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "churn.db"
OUT_PATH = ROOT / "reports" / "sql_results.md"


def to_markdown(cursor: sqlite3.Cursor) -> str:
    header = [c[0] for c in cursor.description]
    rows = [header, ["---"] * len(header), *cursor.fetchall()]
    return "\n".join("| " + " | ".join(str(v) for v in row) + " |" for row in rows)


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit("Нет базы data/churn.db. Сначала запустите src/load_data.py")
    parts = ["# Результаты SQL-запросов", "Файл создан скриптом `src/run_sql.py`."]
    with closing(sqlite3.connect(DB_PATH)) as conn:
        for path in sorted((ROOT / "sql").glob("*.sql")):
            parts.append(f"## {path.name}")
            # Запросы разделены «;», комментарии перед запросом становятся подписью
            for query in path.read_text(encoding="utf-8").split(";"):
                if not query.strip():
                    continue
                notes = [s[2:].strip() for s in query.splitlines() if s.startswith("--")]
                parts += ["  \n".join(notes), to_markdown(conn.execute(query))]
    OUT_PATH.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"Готово: {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
