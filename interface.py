import sqlite3
import streamlit as st
import pandas as pd

from importer import load_validated_csv
from database_setup import import_trades
from database_setup import load_saved_trades
from account_creation import create_user
from account_creation import create_user, sign_in

if "page" not in st.session_state:
    st.session_state.page = "upload"

st.title('Gambling tax exports tool')
st.subheader('Instructions')
st.write("""
        1. Upload your CSV file.
        2. The software will validate the data and reject the import if there are any errors.
        3. If the import is successful, you will see a summary of your trades and P&L.
        4. You can then export the data to a CSV file for tax reporting purposes.
    """)

left, right = st.columns(2)

with left:
    st.subheader('Saved dashboard')
    st.write("""
        If you have previously saved your trades to the database,
        you can view them here. Only available to those with accounts.
    """)

    if st.button("Saved trades"):
        st.session_state.page = "saved_trades"

    if st.session_state.page == "saved_trades":
        user_id = st.session_state.get("user_id")

        if user_id is None:
            st.info("Sign in to view your saved trades.")
        else:
            try:
                saved_df = load_saved_trades(user_id)
            except (sqlite3.Error, pd.errors.DatabaseError):
                st.error("Couldn't load saved trades. Please try again.")
            else:
                if saved_df.empty:
                    st.info(
                        "No saved trades yet. Upload and import a CSV "
                        "to get started."
                    )
                else:
                    st.dataframe(saved_df)

with right:
    if st.session_state.page == "upload":
        st.title("Upload CSV")
        st.subheader('Upload your CSV file')
        st.write("Please only upload CSV files in the supported Kalshi format.")

        file = st.file_uploader(
            "Upload CSV",
            type=["csv"],
            key="file_uploader"
        )

        if file is not None:
            try:
                df = load_validated_csv(file)
            except pd.errors.EmptyDataError:
                st.error("The uploaded CSV is empty or has no header.")
                st.stop()
            except ValueError as e:
                st.error(str(e))
                st.stop()

            st.write(df.head())
            st.subheader("Import your data")
            st.write("""
                Optionally save your trades to the database for future reference.
                If you skip this step, you will need to upload your CSV again
                to view these trades.
            """)

            display_df = df.rename(columns={
                "realized_pnl_with_fees_dollars": "realized pnl with fees dollars",
                "trade_number": "trade number"
            })

            if st.button("Import to database", key="import_button"):
                result = import_trades(df, file.getvalue(), file.name)

                if result == "already_imported":
                    st.info("This file has already been imported.")
                elif result == "imported":
                    st.success("Trades imported and saved to the database.")

            money_column = "realized pnl with fees dollars"

            display_df[money_column] = pd.to_numeric(
                display_df[money_column],
                errors="coerce"
            )

            if display_df[money_column].isna().any():
                st.error("The P&L column contains invalid or missing numbers.")
            else:
                display_df["trade number"] = range(1, len(display_df) + 1)

                total_pnl = display_df[money_column].sum()
                st.metric("Total Profit and Loss", f"${total_pnl:,.2f}")

                display_df["cumulative pnl"] = display_df[money_column].cumsum()

                st.subheader("Total Profit and Loss")
                st.line_chart(
                    display_df,
                    x="trade number",
                    y="cumulative pnl"
                )

                st.subheader("Profit and Loss by Trade")
                st.line_chart(
                    display_df,
                    x="trade number",
                    y=money_column
                )

        else:
            st.info("Upload a CSV file to proceed.")


# streamlit run interface.py