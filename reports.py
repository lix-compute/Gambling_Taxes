import pandas as pd
import sqlite3

connection = sqlite3.connect("gambling.db")


summary = connection.execute("""
    SELECT
        COUNT(*),
        COALESCE(SUM(
            CAST(open_fees_dollars AS REAL)
            + CAST(close_fees_dollars AS REAL)
        ), 0),
        COALESCE(SUM(
            CAST(realized_pnl_without_fees_dollars AS REAL)
        ), 0),
        COALESCE(SUM(
            CAST(realized_pnl_with_fees_dollars AS REAL)
        ), 0)
    FROM trades
""").fetchone()

print(f"Total trades: {summary[0]}")
print(f"Total fees: ${summary[1]:.8f}")
print(f"P&L before fees: ${summary[2]:.8f}")
print(f"P&L after fees: ${summary[3]:.8f}")

connection.close()

