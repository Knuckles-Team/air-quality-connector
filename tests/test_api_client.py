"""Tests of the air-quality client logic and its declarations. SDK behavior is tested by the SDK plugin."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastmcp import FastMCP
from scion_sdk.exceptions import RefusalError

from air_quality_connector.api_client import Api
from air_quality_connector.connector_contracts import LOCATIONS
from air_quality_connector.connector_sources import SOURCES
from air_quality_connector.tools import register_reference_tools

PKG = Path(__file__).resolve().parents[1] / "air_quality_connector"


def _response(payload: Any) -> MagicMock:
    response = MagicMock()
    response.json.return_value = payload
    return response


# spec: CONN-AIR-QUALITY-CONNECTOR-R001
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R001")
def test_station_observations_reads_its_endpoints(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAQ_API_KEY", "test-account-key")
    http = MagicMock()
    http.get.side_effect = [
        _response({"results": [{"id": 123, "name": "A station"}]}),
        _response({"results": [{"parameter": "pm25", "value": 12.5, "unit": "ug/m3"}]}),
    ]
    factory = MagicMock(return_value=http)

    out = Api(factory).get_station_observations("4,44,5,45")

    factory.assert_called_once_with()
    catalog, latest = http.get.call_args_list
    assert catalog.args[0] == "/v3/locations"
    assert catalog.kwargs["params"]["bbox"] == "4,44,5,45"
    assert catalog.kwargs["params"]["limit"] == 1000
    assert latest.args[0] == "/v3/locations/123/latest"
    assert latest.kwargs["params"]["limit"] == 1000
    assert out["bbox"] == "4,44,5,45"
    assert out["stations"] == [{"id": 123, "name": "A station"}]
    assert out["observations"] == [
        {
            "location_id": 123,
            "latest": [{"parameter": "pm25", "value": 12.5, "unit": "ug/m3"}],
        }
    ]


# spec: CONN-AIR-QUALITY-CONNECTOR-R001
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R001")
def test_a_station_without_an_integer_id_is_skipped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAQ_API_KEY", "test-account-key")
    http = MagicMock()
    http.get.return_value = _response(
        {"results": [{"id": "not-an-id", "name": "A station"}]}
    )
    factory = MagicMock(return_value=http)

    out = Api(factory).get_station_observations("4,44,5,45")

    assert (
        http.get.call_count == 1
    )  # only the catalog read; no path is built from the id
    assert out["observations"] == []


# spec: CONN-AIR-QUALITY-CONNECTOR-R001
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R001")
@pytest.mark.parametrize(
    "bbox",
    [
        "",
        "4,44,5",
        "4,44,5,45,6",
        "w,s,e,n",
        "4,44,5,44",
        "5,44,4,45",
        "4,45,5,44",
        "181,0,182,1",
        "0,-91,1,1",
        "nan,0,1,1",
        "inf,0,1,1",
        "4,44,5,45," + " " * 200,
    ],
)
def test_a_bbox_outside_the_admitted_form_refuses(bbox: str) -> None:
    with pytest.raises(RefusalError) as error:
        Api(MagicMock()).get_station_observations(bbox)
    assert error.value.reason == "BAD_BBOX"


# spec: CONN-AIR-QUALITY-CONNECTOR-R001
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R001")
def test_a_full_page_refuses_the_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAQ_API_KEY", "test-account-key")
    full_catalog = _response({"results": [{"id": i} for i in range(1000)]})
    http = MagicMock()
    http.get.return_value = full_catalog
    with pytest.raises(RefusalError) as error:
        Api(MagicMock(return_value=http)).get_station_observations("4,44,5,45")
    assert error.value.reason == "ACQUISITION_LIMIT"
    assert http.get.call_count == 1

    catalog = _response({"results": [{"id": 123}]})
    full_latest = _response({"results": [{"parameter": "pm25"}] * 1000})
    http = MagicMock()
    http.get.side_effect = [catalog, full_latest]
    with pytest.raises(RefusalError) as error:
        Api(MagicMock(return_value=http)).get_station_observations("4,44,5,45")
    assert error.value.reason == "ACQUISITION_LIMIT"


# spec: CONN-AIR-QUALITY-CONNECTOR-R001
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R001")
def test_the_reference_reads_carry_their_documents() -> None:
    factory = MagicMock()
    api = Api(factory)

    eea = api.get_eea_bands()
    epa = api.get_epa_breakpoints()

    factory.assert_not_called()
    assert eea["limits"]["PM2.5"]["upper_bounds"] == [5, 15, 50, 90, 140]
    assert [band["label"] for band in eea["bands"]] == [
        "Good",
        "Fair",
        "Moderate",
        "Poor",
        "Very poor",
        "Extremely poor",
    ]
    assert [category["label"] for category in epa["categories"]] == [
        "Good",
        "Moderate",
        "Unhealthy for Sensitive Groups",
        "Unhealthy",
        "Very Unhealthy",
        "Hazardous",
    ]
    assert epa["breakpoints"]["PM2.5"]["rows"][0] == [0, 9.0, 0, 50]
    for name in ("eea-bands.json", "epa-breakpoints.json"):
        json.loads((PKG / "reference" / name).read_text(encoding="utf-8"))


# spec: CONN-AIR-QUALITY-CONNECTOR-R001
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R001")
def test_the_reference_documents_are_served_as_data_resources() -> None:
    async def served_uris() -> set[str]:
        server = FastMCP("air-quality-connector")
        register_reference_tools(server)
        resources = await server.list_resources()
        return {str(resource.uri) for resource in resources}

    assert asyncio.run(served_uris()) == {
        "reference://eea-bands",
        "reference://epa-breakpoints",
    }


# spec: CONN-AIR-QUALITY-CONNECTOR-R005
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R005")
def test_the_reference_reads_need_no_key_and_build_no_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("OPENAQ_API_KEY", raising=False)
    factory = MagicMock()
    api = Api(factory)

    eea = api.get_eea_bands()
    epa = api.get_epa_breakpoints()

    factory.assert_not_called()
    assert eea["limits"]["PM2.5"]["upper_bounds"] == [5, 15, 50, 90, 140]
    assert epa["breakpoints"]["PM2.5"]["rows"][0] == [0, 9.0, 0, 50]


# spec: CONN-AIR-QUALITY-CONNECTOR-R005
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R005")
def test_the_observation_read_refuses_without_a_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("OPENAQ_API_KEY", raising=False)
    factory = MagicMock()

    with pytest.raises(ValueError) as raised:
        Api(factory).get_station_observations("4,44,5,45")

    message = str(raised.value)
    assert "OPENAQ_KEY_UNAVAILABLE" in message
    assert "OPENAQ_API_KEY" in message
    factory.assert_not_called()


# spec: CONN-AIR-QUALITY-CONNECTOR-R005
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R005")
@pytest.mark.parametrize("key", ["", "leak-sentinel\r\nvalue"])
def test_an_unusable_key_refuses_and_never_leaks_it(
    monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    monkeypatch.setenv("OPENAQ_API_KEY", key)
    factory = MagicMock()

    with pytest.raises(ValueError) as raised:
        Api(factory).get_station_observations("4,44,5,45")

    message = str(raised.value)
    assert "OPENAQ_KEY_UNAVAILABLE" in message
    assert "leak-sentinel" not in message
    factory.assert_not_called()


# spec: CONN-AIR-QUALITY-CONNECTOR-R005
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R005")
def test_the_observation_read_builds_the_client_only_with_a_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAQ_API_KEY", "test-account-key")
    http = MagicMock()
    http.get.side_effect = [
        _response({"results": [{"id": 123, "name": "A station"}]}),
        _response({"results": [{"parameter": "pm25", "value": 12.5, "unit": "ug/m3"}]}),
    ]
    factory = MagicMock(return_value=http)

    out = Api(factory).get_station_observations("4,44,5,45")

    factory.assert_called_once_with()
    assert out["observations"][0]["location_id"] == 123


# spec: CONN-AIR-QUALITY-CONNECTOR-R002
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R002")
def test_the_declared_sources_stay_empty() -> None:
    assert SOURCES == ()


# spec: CONN-AIR-QUALITY-CONNECTOR-R003
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R003")
def test_the_ontology_declares_only_sync_bookkeeping() -> None:
    body = (PKG / "ontology" / "air-quality.ttl").read_text(encoding="utf-8")

    assert ":AirQualitySyncRun a owl:Class" in body
    assert "rdfs:subClassOf core:Event" in body
    assert "owl:imports" not in body
    for domain_class in (
        ":AirQualityObservation a",
        ":Observation a",
        ":WeatherObservation a",
        ":Person a",
    ):
        assert domain_class not in body, f"the connector redeclares {domain_class}"


# spec: CONN-AIR-QUALITY-CONNECTOR-R004
@pytest.mark.spec("CONN-AIR-QUALITY-CONNECTOR-R004")
def test_the_connector_never_tracks_a_person() -> None:
    for location in LOCATIONS:
        assert all("person" not in held.lower() for held in location.holds)
    body = (PKG / "ontology" / "air-quality.ttl").read_text(encoding="utf-8")
    assert ":Person" not in body
    for prompt in sorted((PKG / "prompts").glob("*.json")):
        document = json.loads(prompt.read_text(encoding="utf-8"))
        assert any(
            "never" in rule.lower() for rule in document["agent"]["guardrails"]["never"]
        )
    skill = (PKG / "skills" / "air-quality-operations" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "never" in skill.lower()
