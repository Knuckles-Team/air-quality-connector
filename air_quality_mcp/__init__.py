"""MCP connector for the OpenAQ air-quality observations."""

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=(
        "Operate the OpenAQ air-quality observations. Read the station "
        "readings of a bounding box and the bundled EEA/EPA reference facts; "
        "never invent a reading the stations do not report, and never compute "
        "an AQI here — the index is the engine's, computed from the EPA "
        "breakpoints."
    ),
)
