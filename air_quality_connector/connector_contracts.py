"""What the air-quality surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
The location names the OpenAQ instance the surface reads and the tool that
reads it; the connector declares no ingest stream (CONN-AIR-QUALITY-CONNECTOR-R002:
air-quality observations have no class in the geospatial vocabulary) and its
own ontology declares only its sync-lifecycle bookkeeping
(CONN-AIR-QUALITY-CONNECTOR-R003).
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

CONTRACTS = (
    ToolUseContract(
        "read-air-quality",
        (
            ToolStep(
                "air_quality_connector_get_station_observations",
                params=("bbox",),
                result=("bbox", "stations", "observations"),
                refusals=(
                    Refusal(
                        "BAD_BBOX",
                        "the bounding box is not four ordered finite coordinates within their ranges",
                    ),
                    Refusal(
                        "ACQUISITION_LIMIT",
                        "a page of the read is full: the bounding box or station exceeds the OpenAQ acquisition limit",
                    ),
                    Refusal(
                        "OPENAQ_KEY_UNAVAILABLE",
                        "the OpenAQ account key OPENAQ_API_KEY is not configured; the read needs it and sends no request",
                    ),
                ),
            ),
            ToolStep(
                "air_quality_connector_get_eea_bands",
                params=(),
                result=("bands", "limits"),
            ),
            ToolStep(
                "air_quality_connector_get_epa_breakpoints",
                params=(),
                result=("categories", "breakpoints"),
            ),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "read-air-quality",
        tools=(
            "air_quality_connector_get_station_observations",
            "air_quality_connector_get_eea_bands",
            "air_quality_connector_get_epa_breakpoints",
        ),
        prompts=("air-quality-operator", "air-quality-steward"),
        skills=("air-quality-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "air_quality_openaq_observations",
        ("AirQualityObservation",),
        "AIR_QUALITY_BASE_URL",
        "air_quality_connector_get_station_observations",
        federation_key="id",
    ),
)
ROLES = (BusinessRole("steward", tasks=("read-air-quality",)),)
