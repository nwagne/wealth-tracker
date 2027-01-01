from test_entries import ENTRY, client  # noqa: F401


def test_copy_month(client):  # noqa: F811
    client.post("/entries", json={**ENTRY, "deposit_chf": "100"})
    url = "/entries/copy?source=2026-11-30&target=2026-12-01"
    assert client.post(url).status_code == 201
    newest = client.get("/entries").json()[0]
    assert newest["month_end"] == "2026-12-31"
    assert float(newest["deposit_chf"]) == 0
    assert client.post(url).status_code == 409
