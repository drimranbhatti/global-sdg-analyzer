import runpy
import sys
from pathlib import Path
from unittest.mock import Mock

import pandas as pd
import pytest
import requests

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def api(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("data").mkdir()
    monkeypatch.setattr(sys, "argv", ["fetch.py", "BGD"])
    get = Mock()
    monkeypatch.setattr(requests, "get", get)
    return get


def response(offset=1):
    rows = [{"date": str(year), "value": year % 5 + offset} for year in range(2010, 2025)]
    reply = Mock()
    reply.json.return_value = [{"pages": 1}, rows[::-1]]
    return reply


def test_retry_then_analyze(api, capsys):
    reply = response()
    api.side_effect = [requests.Timeout(), reply] + [response(i) for i in range(2, 16)]
    runpy.run_path(str(ROOT / "fetch.py"))
    assert api.call_args_list[0] == api.call_args_list[1]
    for call in api.call_args_list:
        assert "/country/BGD/" in call.args[0] or "/country/USA/indicator/FP.CPI.TOTL" in call.args[0]
        assert call.kwargs["timeout"] > 0

    capsys.readouterr()
    runpy.run_path(str(ROOT / "analyze.py"))
    assert "BY DECADE" in capsys.readouterr().out
    data = pd.read_csv("data/BGD_enriched.csv", index_col="year")
    assert data.index.is_monotonic_increasing
    assert data.loc[2024, "poverty_national_pct"] == 5
    assert data.loc[2024, "ext_debt_gdp"] == pytest.approx(11 / 14 * 100)


@pytest.mark.parametrize("failure", [requests.Timeout(), [{"message": "API error"}]])
def test_failed_indicator_never_reuses_previous_values(api, failure):
    if isinstance(failure, list):
        invalid = Mock()
        invalid.json.return_value = failure
        failure = invalid
    api.side_effect = [response()] + [failure] * 4
    with pytest.raises((requests.Timeout, ValueError)):
        runpy.run_path(str(ROOT / "fetch.py"))
    assert api.call_count == 5
    assert not list(Path("data").iterdir())
