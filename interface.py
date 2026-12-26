import streamlit as st
import pandas as pd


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
    df = pd.read_csv(file, dtype=str, keep_default_na=False)

    st.write(df.head())

    money_column = "realized_pnl_with_fees_dollars"

    if money_column not in df.columns:
        st.error(f"Missing column: {money_column}")
        st.write("Columns found:", df.columns.tolist())
    else:
        df[money_column] = pd.to_numeric(
            df[money_column],
            errors="coerce"
        )

        if df[money_column].isna().any():
            st.error("The P&L column contains invalid or missing numbers.")
        else:
            df["trade_number"] = range(1, len(df) + 1)

            st.success("CSV loaded and P&L values checked.")

            st.line_chart(
                df,
                x="trade_number",
                y=money_column
            )
else:
    st.info("Upload a CSV file to proceed.")

    
st.write("Normal ABCabc123")
st.write("*Italic ABCabc123*")
st.write("**Bold ABCabc123**")
st.write("***Bold-italic ABCabc123***")
st.write("`Code ABCabc123`")






#streamlit run interface.py