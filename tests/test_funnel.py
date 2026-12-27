import json

from analyse import compare_devices, run, sample


def ev(name, t, sid=1, user="a"):
    return {"event_name": name, "event_timestamp": t * 1_000_000, "user_pseudo_id": user, "device": "mobile", "source": "google",
            "event_params": [{"key": "ga_session_id", "int_value": sid, "string_value": None}, {"key": "page_location", "int_value": None, "string_value": f"/p{t}"}]}


def test_sessions_and_step_order(tmp_path):
    f = tmp_path / "e.ndjson"
    events = [ev("page_view", 1), ev("view_item", 2), ev("add_to_cart", 3), ev("begin_checkout", 4), ev("purchase", 5),
              ev("add_to_cart", 10, 2), ev("view_item", 11, 2), ev("page_view", 1, 1, "b")]
    f.write_text("\n".join(map(json.dumps, events))); con = run(f)
    assert con.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] == 3
    assert con.execute("SELECT landing_page FROM sessions WHERE session_key = 'a-1'").fetchone()[0] == "/p1"
    assert con.execute("SELECT sessions, viewed, carted, checkout, purchased FROM funnel").fetchone() == (3, 2, 1, 1, 1)   # cart before view doesn't count


def test_sample_shows_the_mobile_checkout_problem(tmp_path):
    sample(tmp_path / "e.ndjson"); con = run(tmp_path / "e.ndjson"); c = compare_devices(con, "purchased", "checkout")
    assert c["mobile"] < c["desktop"] and c["p_value"] < .01
    for r in con.execute("SELECT sessions, viewed, carted, checkout, purchased FROM funnel").fetchall():
        assert list(r) == sorted(r, reverse=True)
