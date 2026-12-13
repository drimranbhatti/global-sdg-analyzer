import csv
from unittest.mock import Mock

import pytest
import requests
import yaml

import build_panel as panel


def response(rows, page=1, pages=1):
    result = Mock()
    result.json.return_value = [{"page": page, "pages": pages}, rows]
    return result


def economy(code, region="SAS"):
    return {"id": code, "region": {"id": region, "value": region}}


def point(country, value):
    return {"countryiso3code": country, "date": "2020", "value": value}


@pytest.fixture
def session(monkeypatch):
    monkeypatch.setattr(panel.time, "sleep", Mock())
    return Mock()


def test_bulk_panel_and_coverage(session, tmp_path):
    session.get.side_effect = [
        requests.Timeout(),
        response([economy("PAK"), economy("WLD", "NA")], 1, 2),
        response([economy("BGD"), economy("LIC", "NA")], 2, 2),
        response([point("PAK", 0), point("WLD", 4)], 1, 2),
        response([point("BGD", None), point("LIC", 8)], 2, 2),
        response([point("BGD", 2.5)]),
    ]
    panel.build(session, {"1": {"A": {}}, "finance": {"B": {}}}, tmp_path)
    with (tmp_path / "panel_long.csv").open() as data:
        assert list(csv.reader(data)) == [
            ["country", "year", "sdg", "indicator", "value"],
            ["PAK", "2020", "1", "A", "0"],
            ["BGD", "2020", "finance", "B", "2.5"],
        ]
    with (tmp_path / "coverage.csv").open() as data:
        assert list(csv.reader(data)) == [
            ["country", "indicator", "observations"],
            ["BGD", "A", "0"], ["PAK", "A", "1"],
            ["BGD", "B", "1"], ["PAK", "B", "0"],
        ]
    calls = session.get.call_args_list
    assert all(call.kwargs["timeout"] > 0 for call in calls)
    assert calls[4].args[0].endswith("/all/indicator/A")
    assert calls[4].kwargs["params"]["source"] == 2
    assert calls[4].kwargs["params"]["date"].startswith("1960:")
    assert calls[4].kwargs["params"]["page"] == 2
    assert panel.time.sleep.call_count == len(calls)


def test_api_error_preserves_previous_build(session, tmp_path):
    existing = tmp_path / "panel_long.csv"
    existing.write_text("previous")
    bad = Mock()
    bad.json.return_value = [{"message": "API error"}]
    session.get.side_effect = [response([economy("PAK")])] + [bad] * 4
    with pytest.raises(ValueError):
        panel.build(session, {"1": {"A": {}}}, tmp_path)
    assert session.get.call_count == 5
    assert existing.read_text() == "previous"
    assert not (tmp_path / "coverage.csv").exists()


def test_catalog():
    groups = yaml.safe_load((panel.ROOT / "sdgs.yaml").read_text())
    assert {"1", "2", "3", "4", "8", "10", "16", "finance"} <= groups.keys()
    for indicators in groups.values():
        assert indicators
        for code, info in indicators.items():
            assert info["unit"]
            assert info["source"] == f"https://data.worldbank.org/indicator/{code}"
