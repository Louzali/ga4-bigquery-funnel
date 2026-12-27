"""Funnel analysis with a significance test: python analyse.py"""
import json
from pathlib import Path

import duckdb
import numpy as np
from scipy.stats import chi2_contingency

SQL = Path(__file__).with_name("sql")


def sample(path: Path, users: int = 6000, seed: int = 17) -> None:
    rng = np.random.default_rng(seed); t0 = 1_793_000_000
    with path.open("w") as f:
        for u in range(users):
            device = str(rng.choice(["mobile", "desktop"], p=[.62, .38])); source = str(rng.choice(["google", "newsletter", "direct"], p=[.55, .2, .25]))
            sid, t = int(rng.integers(1e9)), t0 + int(rng.integers(0, 30 * 86400)); page = str(rng.choice(["/", "/sale", "/blog"], p=[.5, .3, .2]))
            steps = [("session_start", 1), ("page_view", 1), ("page_view", .6), ("view_item", .8), ("add_to_cart", .32),
                     ("begin_checkout", .62), ("purchase", .42 if device == "mobile" else .63)]
            for name, p in steps:
                if rng.random() > p:
                    if name == "page_view":
                        continue
                    break
                t += int(rng.integers(3, 90))
                f.write(json.dumps({"event_name": name, "event_timestamp": t * 1_000_000, "user_pseudo_id": f"u{u}", "device": device, "source": source,
                                    "event_params": [{"key": "ga_session_id", "int_value": sid, "string_value": None}, {"key": "page_location", "int_value": None, "string_value": page}]}) + "\n")


def run(path: Path) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute(f"CREATE TABLE events AS SELECT * FROM read_json('{path.as_posix()}', format='newline_delimited')")
    for s in sorted(SQL.glob("*.sql")):
        con.execute(s.read_text())
    return con


def compare_devices(con, step: str, base: str) -> dict:
    """Is the step rate really different between mobile and desktop, or could it be chance?"""
    r = {d: (s, b) for d, s, b in con.execute(f"SELECT device, {step}, {base} FROM funnel").fetchall()}
    p = chi2_contingency([[s, b - s] for s, b in r.values()])[1]
    return {"mobile": r["mobile"][0] / r["mobile"][1], "desktop": r["desktop"][0] / r["desktop"][1], "p_value": float(p)}


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True); sample(Path("data/events.ndjson")); con = run(Path("data/events.ndjson"))
    print(con.execute("FROM funnel").df().to_string(index=False), "\n"); print(con.execute("FROM landing_pages").df().to_string(index=False), "\n")
    for step, base in (("carted", "viewed"), ("checkout", "carted"), ("purchased", "checkout")):
        c = compare_devices(con, step, base)
        print(f"{base} -> {step}: mobile {c['mobile']:.1%}, desktop {c['desktop']:.1%}, p = {c['p_value']:.4f} ({'real difference' if c['p_value'] < .05 else 'could be chance'})")
