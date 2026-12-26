import streamlit as st
import pandas as pd
from importer import load_validated_csv
from database_setup import import_trades
st.title('Gambling tax exports tool')


left, right = st.columns(2)
with left:
    st.subheader('Instructions')
    st.write("""
        1. Upload your CSV file.
        2. The software will validate the data and reject the import if there are any errors.
        3. If the import is successful, you will see a summary of your trades and P&L.
        4. You can then export the data to a CSV file for tax reporting purposes.
    """)
with right:
    st.subheader('Upload your CSV file')
    st.write("***Please only upload Kalshi CSV files for now otherwise you will more than likely break this software.")
    file = st.file_uploader("Upload CSV", type=["csv"], key="file_uploader")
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
    st.write("""This will save your data to a database for future refrence.
is optional and you can skip this step if you want tokeep your data private. 
Keep in mind that if you skip this step, you will have to re-upload
 your CSV file every time you want to use this tool.""")
    
    display_df = df.rename(columns={
        "realized_pnl_with_fees_dollars": "realized pnl with fees dollars",
        "trade_number": "trade number"
    })

    if st.button("Import to database", key="import_button"):
        result = import_trades(df, file.getvalue(), file.name)

        if result == "already_imported":
            st.success("This file has already been imported.")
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


#Import button section, if we want to save to a 
# database we probably want to add a login so it stays private but that can 
# can be later on



#streamlit run interface.py