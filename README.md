# Customer Personality Analysis — Interactive Dashboard

## Project overview
This project analyzes the Customer Personality Analysis dataset. The dashboard is built with Streamlit, Pandas, NumPy, Matplotlib and Seaborn.

## Dataset
- `data/marketing_campaign.csv` — original uploaded dataset.
- `data/marketing_campaign_cleaned.csv` — cleaned dataset used by the dashboard.
- The cleaned data contains **2,240 customer records**.
- The cleaning rule removes only exact duplicate rows across every column, including the customer ID. No customer records were removed in this dataset.
- The 24 missing Income values were filled using the median.

> Add the verified public dataset source URL and license here before final academic submission. Do not claim a license or source URL unless verified from the original download page.

## Features
- Date range filter
- Education multi-select
- Marital-status multi-select
- Income range slider
- Total-spending range slider
- Text search by customer ID, education or marital status
- Reset all filters
- KPI cards
- Ten visualizations: pie, histogram, line, bar, scatter, box, heatmap, area, count and violin
- Download filtered records as CSV

All filters are applied to one filtered dataframe, so the KPI cards, charts and table update together.

## Run locally
1. Install Python 3.10 or later.
2. Open a terminal in this project folder.
3. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

5. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## Project files
- `app.py` — Streamlit dashboard.
- `filters.py` — shared filter function.
- `requirements.txt` — dependencies.
- `data/` — original and cleaned CSV files.
- `chart_pictures/` — generated PNG chart assets.
- `notebooks/` — place the completed `analysis.ipynb` notebook here.

## Academic submission checklist
- Verify and add the dataset source URL and license.
- Add the completed `analysis.ipynb` to `notebooks/`.
- Test the dashboard on the computer used for demonstration.
- Demonstrate the filters, KPI cards, charts and CSV download in a 5–10 minute walkthrough.
