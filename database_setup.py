import sqlite3
from pathlib import Path
from importer import load_validated_csv
import hashlib 


def import_trades(df, file_bytes, file_name):
    file_hash = hashlib.sha256(file_bytes).hexdigest()
    connection = sqlite3.connect("gambling.db")

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS imports (
                id INTEGER PRIMARY KEY,
                file_hash TEXT NOT NULL UNIQUE,
                file_name TEXT NOT NULL
            )
        """)

        existing_import = connection.execute(
            "SELECT id FROM imports WHERE file_hash = ?",
            (file_hash,)
        ).fetchone()

        if existing_import is not None:
            return "already imported"
            raise SystemExit

        # Save the fingerprint in the same transaction as the trades.
        connection.execute("""
            INSERT INTO imports (file_hash, file_name)
            VALUES (?, ?)
        """, (file_hash, file_name))

        connection.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY,
                user_id TEXT NOT NULL,
                market_ticker TEXT NOT NULL,
                side TEXT NOT NULL,
                quantity_fp TEXT NOT NULL,
                realized_pnl_with_fees_dollars TEXT NOT NULL,
                entry_price_dollars TEXT NOT NULL,
                exit_price_dollars TEXT NOT NULL,
                open_fees_dollars TEXT NOT NULL,
                close_fees_dollars TEXT NOT NULL,
                realized_pnl_without_fees_dollars TEXT NOT NULL,
                open_timestamp TEXT NOT NULL,
                close_timestamp TEXT NOT NULL,
                subtrader_id TEXT NOT NULL,
                type TEXT NOT NULL
            )
        """)

        columns = [
            "market_ticker",
            "side",
            "quantity_fp",
            "realized_pnl_with_fees_dollars",
            "entry_price_dollars",
            "exit_price_dollars",
            "open_fees_dollars",
            "close_fees_dollars",
            "realized_pnl_without_fees_dollars",
            "open_timestamp",
            "close_timestamp",
            "subtrader_id",
            "type"
        ]

        records = df[columns].itertuples(index=False, name=None)

        connection.executemany("""
            INSERT INTO trades (
                market_ticker,
                side,
                quantity_fp,
                realized_pnl_with_fees_dollars,
                entry_price_dollars,
                exit_price_dollars,
                open_fees_dollars,
                close_fees_dollars,
                realized_pnl_without_fees_dollars,
                open_timestamp,
                close_timestamp,
                subtrader_id,
                type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, records)

        connection.commit()

        return "imported"

        total = connection.execute(
            "SELECT COUNT(*) FROM trades"
        ).fetchone()[0]

        print(f"Total trades in database: {total}")

        
    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def load_saved_trades(user_id):
    connection = sqlite3.connect("gambling.db")

    try:
        return pd.read_sql_query(
            """
            SELECT *
            FROM trades
            WHERE user_id = ?
            ORDER BY close_timestamp, id
            """,
            connection,
            params=(user_id,)
        )
    finally:
        connection.close()

