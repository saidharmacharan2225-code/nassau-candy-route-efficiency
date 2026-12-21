# Factory-to-Customer Shipping Route Efficiency – Nassau Candy Distributor
Route-level logistics analytics + interactive Streamlit dashboard.

- `analysis.py` – cleaning, feature engineering (lead time, factory mapping, Route = Factory → State), KPIs (avg lead, volume, delay frequency, normalised efficiency score)
- `app.py` – Streamlit dashboard (route leaderboard, US heatmap, ship-mode comparison, drill-down; date/region/state/mode/threshold filters)
- `report.py` – dependency-free reproduction of headline numbers
- `PAPER.md` – research paper

Run: `pip install -r requirements.txt && streamlit run app.py`
Deploy: push to GitHub → share.streamlit.io → pick repo, main file `app.py`.
