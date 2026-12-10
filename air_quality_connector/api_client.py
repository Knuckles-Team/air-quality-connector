"""The OpenAQ air-quality operations. The SDK serves one MCP tool per public method.

OpenAQ (api.openaq.org) serves worldwide station observations through its v3
API: the locations search (`/v3/locations?bbox=<west,south,east,north>`) and
the latest values of one location (`/v3/locations/{id}/latest`). v3 needs a
free private-account key: the SDK-governed auth declaration sends it as the
`X-API-Key` header from env `OPENAQ_API_KEY` (GEV reads the same endpoints
through a local proxy with that key). The key resolves lazily, inside the
observation read that calls the API: that read refuses `OPENAQ_KEY_UNAVAILABLE`
while no usable key is configured, and the bundled reference reads build no
client and need no key. Read-only: the surface has no write or delete path.

The EEA European Air Quality Index bands and the US EPA AQI breakpoints are
static reference data — no runtime read from the EEA or the EPA — bundled as
small JSON documents under `air_quality_connector/reference/` and served as read
tools beside the observations.

AQI computation is NOT this connector's job: the connector serves the raw
observations and the reference facts; the AQI is computed engine-side from
the EPA breakpoints (MEDULLA-GEOSPATIAL-R003 domain maths stay in the
engine). Air-quality observations have no class in the medulla geospatial-v1
vocabulary — they stay environment-v1 territory — so the connector declares
no ingest stream (CONN-AIR-QUALITY-CONNECTOR-R002) and never redeclares a domain
class (CONN-AIR-QUALITY-CONNECTOR-R003).
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from pathlib import Path
from typing import Any

from scion_sdk.auth.values import resolved_credential
from scion_sdk.credentials.resolver import CredentialUnavailableError
from scion_sdk.exceptions import RefusalError

#: One OpenAQ page: a full page means the read exceeds the acquisition limit.
PAGE_LIMIT = 1000
#: The longest bbox string admitted (the same cap GEV's viewport parser holds).
_MAX_BBOX_LEN = 160

LOCATIONS_PATH = "/v3/locations"
LATEST_PATH = "/v3/locations/{location_id}/latest"

REFERENCE_DIR = Path(__file__).resolve().parent / "reference"

#: The account key the observation read needs; ``auth.py`` declares the SDK
#: auth scheme that sends it, and the reference reads need no key at all.
OPENAQ_API_KEY_ENV = "OPENAQ_API_KEY"
#: The secret reference the SDK resolver reads for that key.
OPENAQ_KEY_REFERENCE = f"env://{OPENAQ_API_KEY_ENV}"
#: The named refusal of the observation read while the key is unavailable.
OPENAQ_KEY_UNAVAILABLE = "OPENAQ_KEY_UNAVAILABLE"


def _bbox_box(bbox: str) -> None:
    """Validate the bounding box: the path-injection and range guard.

    A bbox is `west,south,east,north`: exactly four comma-separated finite
    numbers, longitudes within [-180, 180], latitudes within [-90, 90], the
    min corner below the max corner. A plain box only — an antimeridian
    crossing is the caller's to split (GEV's `splitBox`).
    """
    if len(bbox) > _MAX_BBOX_LEN:
        raise RefusalError(
            "BAD_BBOX", f"bbox {bbox!r} is longer than the admitted form"
        )
    fields = bbox.split(",")
    if len(fields) != 4:
        raise RefusalError("BAD_BBOX", f"bbox {bbox!r} is not west,south,east,north")
    try:
        west, south, east, north = (float(field.strip()) for field in fields)
    except ValueError:
        raise RefusalError(
            "BAD_BBOX", f"bbox {bbox!r} is not four finite coordinates"
        ) from None
    if not all(math.isfinite(value) for value in (west, south, east, north)):
        raise RefusalError("BAD_BBOX", f"bbox {bbox!r} is not four finite coordinates")
    if abs(west) > 180 or abs(east) > 180:
        raise RefusalError(
            "BAD_BBOX", f"bbox {bbox!r} has a longitude outside [-180, 180]"
        )
    if abs(south) > 90 or abs(north) > 90:
        raise RefusalError(
            "BAD_BBOX", f"bbox {bbox!r} has a latitude outside [-90, 90]"
        )
    if west >= east or south >= north:
        raise RefusalError(
            "BAD_BBOX", f"bbox {bbox!r} has its min corner at or above its max corner"
        )


def reference_document(name: str) -> dict[str, Any]:
    """One bundled reference document, read from the package (no network).

    Public because the connector's :mod:`air_quality_connector.tools` registrar serves
    the same documents as MCP data resources beside the observation tool.
    """
    return json.loads((REFERENCE_DIR / name).read_text(encoding="utf-8"))


def _require_openaq_key() -> None:
    """Refuse the observation read while the account key is unavailable.

    The secret resolves here — inside the tool that calls the API — through
    the SDK resolver; the refusal names the code and never a value. The read
    builds no client and sends no request without a usable key.
    """
    try:
        resolved_credential(OPENAQ_KEY_REFERENCE, None)
    except (CredentialUnavailableError, ValueError):
        raise ValueError(
            f"{OPENAQ_KEY_UNAVAILABLE}: the station-observations read needs the "
            f"OpenAQ account key {OPENAQ_API_KEY_ENV}; it is not configured or "
            "not usable as a request header"
        ) from None


class Api:
    """One method per OpenAQ air-quality API operation."""

    def __init__(self, http: Callable[[], Any]) -> None:
        # The SDK-governed client factory from `auth.py`; it builds the client
        # on first call, so the key resolves inside the read that calls the
        # API, never at server start.
        self._http = http

    def get_station_observations(self, bbox: str) -> dict[str, Any]:
        """GET /v3/locations?bbox=... then GET /v3/locations/{id}/latest: read the station observations of a bounding box.

        `bbox` is `west,south,east,north` (GEV reads the same endpoints
        through a local proxy with its `OPENAQ_API_KEY`). One catalog page
        and one latest-values page per station are read; a full page (1000
        rows) refuses — paging beyond one page belongs to the SDK source
        lifecycle, not to this read. The read needs the account key and
        refuses `OPENAQ_KEY_UNAVAILABLE` without it. Read-only.
        """
        _bbox_box(bbox)
        _require_openaq_key()
        http = self._http()
        catalog = http.get(
            LOCATIONS_PATH,
            params={
                "bbox": bbox,
                "limit": PAGE_LIMIT,
                "page": 1,
                "order_by": "id",
                "sort_order": "asc",
                "mobile": "false",
            },
        ).json()
        stations = catalog.get("results") or []
        if len(stations) >= PAGE_LIMIT:
            raise RefusalError(
                "ACQUISITION_LIMIT",
                "the bounding box exceeds the OpenAQ acquisition limit; the catalog pages through the SDK lifecycle",
            )
        observations: list[dict[str, Any]] = []
        for station in stations:
            location_id = station.get("id")
            if not isinstance(location_id, int) or isinstance(location_id, bool):
                continue
            latest = http.get(
                LATEST_PATH.format(location_id=location_id),
                params={"limit": PAGE_LIMIT, "page": 1},
            ).json()
            rows = latest.get("results") or []
            if len(rows) >= PAGE_LIMIT:
                raise RefusalError(
                    "ACQUISITION_LIMIT",
                    f"station {location_id} exceeds the OpenAQ acquisition limit",
                )
            observations.append({"location_id": location_id, "latest": rows})
        return {"bbox": bbox, "stations": stations, "observations": observations}

    def get_eea_bands(self) -> dict[str, Any]:
        """Read the bundled EEA European Air Quality Index bands (no network, no key).

        The revised hourly pollutant bands (PM2.5, PM10, NO2, O3, SO2) and
        their category names, with the WHO-based carbon monoxide steps.
        Static reference data (EEA, CC BY 4.0); GEV reads nothing from the
        EEA at runtime either.
        """
        return reference_document("eea-bands.json")

    def get_epa_breakpoints(self) -> dict[str, Any]:
        """Read the bundled US EPA AQI breakpoints (no network, no key).

        The AQI categories and the Table 6 breakpoints of the Technical
        Assistance Document for the Reporting of Daily Air Quality. Static
        reference data (U.S. public domain); the AQI itself is computed
        engine-side, never here.
        """
        return reference_document("epa-breakpoints.json")
