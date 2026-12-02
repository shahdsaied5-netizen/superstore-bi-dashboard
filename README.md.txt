# 📊 Superstore Sales BI Dashboard

An interactive business-intelligence dashboard built with **Streamlit** and
**Plotly** over the **Sample Superstore** retail dataset (Kaggle).

BIDM — Section 5 assignment.

## Features

- **Clean dataset** — the Sample Superstore retail dataset ships in
  `data/superstore.csv` and loads through a relative path with
  `@st.cache_data`.
- **4 sidebar filters** — order-date range, region, category and segment —
  with empty-state handling (the app warns and stops instead of crashing when
  a filter matches nothing).
- **5 KPI metric cards** — total sales, total profit, profit margin, orders
  and average discount, each with a delta against the previous period of the
  same length.
- **4 interactive Plotly visuals**:
  - Trend: monthly sales & profit line chart
  - Comparison: sales by sub-category bar chart (coloured by profit)
  - Relationship: sales vs profit bubble chart per sub-category
  - Drilldown: Region → Category → Sub-Category sunburst
- **Automated insight callout** — the app computes the leading sub-category,
  the weakest profit line and the most profitable region from the filtered
  data and prints them as callouts.
- **Filtered CSV download** — one click exports exactly what the filters show.

## Project structure

```
├── app.py                  # the Streamlit app
├── requirements.txt        # pinned dependencies
├── .gitignore
├── .streamlit/
│   └── config.toml         # custom theme
├── data/
│   └── superstore.csv      # Sample Superstore dataset (Kaggle)
└── README.md
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens at <http://localhost:8501>.

## Deploy on Streamlit Community Cloud (free, live public URL)

1. Push this repo to GitHub:
   ```bash
   git init
   git add .
   git commit -m "feat: add superstore BI dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-username>/superstore-bi-dashboard.git
   git push -u origin main
   ```
2. Go to <https://share.streamlit.io>, sign in with GitHub and click
   **New app**.
3. Pick the repo, branch `main`, file `app.py`, then **Deploy**. You get a
   public URL like `https://<your-app>.streamlit.app` within a minute or two.

## Commit style

Commits follow [Conventional Commits](https://www.conventionalcommits.org):
`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`.

## Data source

Sample Superstore sales dataset, widely used on Kaggle (e.g.
<https://www.kaggle.com/datasets/vivek468/superstore-dataset-final>).
9,994 order lines: order/ship dates, segment, region, category,
sub-category, sales, quantity, discount and profit.
