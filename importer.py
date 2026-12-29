import pandas as pa


def load_validated_csv(file_path):
    df = pa.read_csv(
        file_path,
        dtype=str,
        keep_default_na=False
    )

    numeric_columns = [
        "quantity_fp",
        "entry_price_dollars",
        "exit_price_dollars",
        "open_fees_dollars",
        "close_fees_dollars",
        "realized_pnl_without_fees_dollars",
        "realized_pnl_with_fees_dollars"
    ]

    date_columns = [
        "open_timestamp",
        "close_timestamp"
    ]

    text_columns = [
        "subtrader_id",
        "type",
        "market_ticker",
        "side"
    ]

    required_columns = numeric_columns + date_columns + text_columns

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    if df.empty:
        raise ValueError("The CSV contains no records.")

    errors = {}
    parsed_dates = {}
    numeric_values = {}

    # Validate numeric values.
    for column in numeric_columns:
        numbers = pa.to_numeric(df[column], errors="coerce")
        numeric_values[column] = numbers

        invalid = numbers.isna() | numbers.isin([
            float("inf"),
            float("-inf")
        ])

        if column == "quantity_fp":
            invalid = invalid | numbers.le(0)

        if column in ["entry_price_dollars", "exit_price_dollars"]:
            invalid = invalid | numbers.lt(0) | numbers.gt(1)

        if column in ["open_fees_dollars", "close_fees_dollars"]:
            invalid = invalid | numbers.lt(0)

        if invalid.any():
            errors[column] = (df.index[invalid] + 2).tolist()

    # Validate timestamps.
    for column in date_columns:
        dates = pa.to_datetime(
            df[column],
            errors="coerce",
            format="ISO8601",
            utc=True
        )

        parsed_dates[column] = dates
        invalid = dates.isna()

        if invalid.any():
            errors[column] = (df.index[invalid] + 2).tolist()

    # Validate text fields for the trade-only sample.
    for column in text_columns:
        text = df[column].str.strip()
        invalid = text.eq("")

        if column == "type":
            invalid = invalid | ~text.isin(["trade"])

        if column == "side":
            invalid = invalid | ~text.isin(["yes", "no"])

        if invalid.any():
            errors[column] = (df.index[invalid] + 2).tolist()

    # Check that trades close after they open.
    invalid_order = (
        parsed_dates["close_timestamp"]
        < parsed_dates["open_timestamp"]
    )

    if invalid_order.any():
        errors["close_before_open"] = (
            df.index[invalid_order] + 2
        ).tolist()

    # Reject the entire import if validation fails.
    if errors:
        for column, rows in errors.items():
            print(f"{column}: invalid values in CSV rows {rows}")

        raise ValueError("Import rejected. Correct the listed values.")

    # Calculate totals using pandas floating-point values.
    gross_pnl = numeric_values[
        "realized_pnl_without_fees_dollars"
    ].sum()

    net_pnl = numeric_values[
        "realized_pnl_with_fees_dollars"
    ].sum()

    total_fees = (
        numeric_values["open_fees_dollars"].sum()
        + numeric_values["close_fees_dollars"].sum()
    )

    print("Validation passed.")
    print(f"Trade rows: {len(df)}")
    print(f"P&L before fees: ${gross_pnl:.8f}")
    print(f"Total fees: ${total_fees:.8f}")
    print(f"P&L after fees: ${net_pnl:.8f}")

    return df
