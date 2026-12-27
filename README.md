# GA4 Funnel Analysis

Where do visitors drop out between viewing a product and paying, and is the difference between mobile and desktop real?

The project works on data shaped like the Google Analytics 4 export to BigQuery, with nested `event_params`:

1. `sql/01_sessions.sql` flattens the events into one row per session
2. `sql/02_funnel.sql` counts each step (only when steps happen in order) and compares landing pages
3. `analyse.py` runs the queries and a chi-square test per step

## Run it

```bash
pip install -r requirements.txt
python analyse.py
pytest -q
```

Queries run locally in DuckDB. In BigQuery, a few functions have other names (`ARG_MIN`, `to_timestamp`, `FILTER`). Events are generated.

## Stack

SQL, Python (SciPy)
