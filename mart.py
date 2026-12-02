"""Access to the dbt mart (DuckDB target). Builds it with dbt if it is missing."""
from pathlib import Path

import duckdb
import pandas as pd

DB_PATH = Path("ecom.duckdb")


def mart_exists():
    if not DB_PATH.exists():
        return False
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute(
            "select count(*) from information_schema.tables where table_name = 'dim_customers'"
        ).fetchone()[0] == 1


def build_mart():
    """Run `dbt build` (models, tests, snapshot) on the DuckDB target, in a separate
    process so that no DuckDB connection stays open in this one."""
    import subprocess
    import sys

    code = "from dbt.cli.main import dbtRunner; import sys; " \
           "r = dbtRunner().invoke(['build', '--profiles-dir', '.', '--target', 'duckdb']); " \
           "sys.exit(0 if r.success else 1)"
    if subprocess.run([sys.executable, "-c", code]).returncode != 0:
        raise RuntimeError("dbt build failed; see logs/dbt.log")


def load_customers():
    if not mart_exists():
        build_mart()
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute("select * from dim_customers").df()


def rfm_segments(customers: pd.DataFrame) -> pd.DataFrame:
    """RFM scores (1-4) for customers who are not churned."""
    active = customers[~customers["is_churned"]].copy()
    active["R"] = pd.qcut(active["recency_days"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
    active["F"] = pd.qcut(active["total_orders"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    active["M"] = pd.qcut(active["lifetime_value_ltv"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)

    def label(r):
        if r.R >= 3 and r.F >= 3 and r.M >= 3:
            return "Champions"
        if r.R >= 3 and (r.F >= 2 or r.M >= 2):
            return "Loyal Customers"
        if r.R <= 2 and r.F >= 2:
            return "At Risk"
        return "Needs Attention"

    active["rfm_segment"] = active.apply(label, axis=1)
    return active


def approaching_churn(customers: pd.DataFrame, from_days=120, to_days=180) -> pd.DataFrame:
    """Active customers whose last completed order is between from_days and to_days old,
    highest lifetime value first."""
    c = customers[(~customers["is_churned"]) & customers["recency_days"].between(from_days, to_days)]
    return c.sort_values("lifetime_value_ltv", ascending=False)
