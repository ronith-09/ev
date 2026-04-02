import os
import sys

import psycopg2
from dotenv import load_dotenv


def main() -> None:
    load_dotenv(".env")

    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "carbonate_db"),
        user=os.getenv("POSTGRES_USER", "carbonate_user"),
        password=os.getenv("POSTGRES_PASSWORD", "carbonate_user"),
    )

    statements = [
        "ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS lock_status VARCHAR(50);",
        "ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS last_synced TIMESTAMPTZ;",
    ]

    try:
        with conn:
            with conn.cursor() as cur:
                for stmt in statements:
                    cur.execute(stmt)
                    print(f"Executed: {stmt}")
    except Exception as exc:
        print("Failed to ensure columns:", exc, file=sys.stderr)
        sys.exit(1)
    finally:
        conn.close()

    print("Screenshot columns are up to date.")


if __name__ == "__main__":
    main()
