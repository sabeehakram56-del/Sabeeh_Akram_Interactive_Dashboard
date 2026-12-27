import pandas as pd

def apply_filters(
    data: pd.DataFrame,
    start_date=None,
    end_date=None,
    education=None,
    marital_status=None,
    income_range=None,
    spending_range=None,
    search_text="",
):
    """Return a filtered copy of the customer data.

    Every selected filter is applied to the same dataframe, so all dashboard
    KPIs and charts can be updated from the returned data.
    """
    filtered = data.copy()

    if "Dt_Customer" in filtered.columns:
        dates = pd.to_datetime(filtered["Dt_Customer"], errors="coerce")
        if start_date is not None:
            filtered = filtered.loc[dates >= pd.Timestamp(start_date)]
            dates = dates.loc[filtered.index]
        if end_date is not None:
            filtered = filtered.loc[dates <= pd.Timestamp(end_date)]

    if education:
        filtered = filtered[filtered["Education"].isin(education)]
    if marital_status:
        filtered = filtered[filtered["Marital_Status"].isin(marital_status)]

    if income_range is not None:
        low, high = income_range
        filtered = filtered[filtered["Income"].between(low, high)]

    if spending_range is not None:
        low, high = spending_range
        filtered = filtered[filtered["Total_Spending"].between(low, high)]

    if search_text and search_text.strip():
        term = search_text.strip().lower()
        text_cols = [c for c in ["ID", "Education", "Marital_Status"] if c in filtered.columns]
        mask = pd.Series(False, index=filtered.index)
        for col in text_cols:
            mask |= filtered[col].astype(str).str.lower().str.contains(term, na=False)
        filtered = filtered[mask]

    return filtered.copy()
