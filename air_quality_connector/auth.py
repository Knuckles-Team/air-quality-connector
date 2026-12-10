"""The one place the air-quality client is declared, from SDK components."""

from scion_sdk.auth.declare import ApiKey, client_factory

from .api_client import Api

# OpenAQ v3 needs a free private-account key: the SDK-governed auth
# declaration sends it from env OPENAQ_API_KEY as the X-API-Key header (GEV
# reads the same endpoints through a local proxy with that key). The bundled
# EEA/EPA reference documents need no client. Auth scheme, TLS profile,
# delegation, retries and credential rotation are SDK components.
_http = client_factory(
    url_env="AIR_QUALITY_BASE_URL",
    auth=ApiKey(env="OPENAQ_API_KEY", header="X-API-Key"),
    tls="air-quality",
    delegation=False,
)


def get_client() -> Api:
    """Return the air-quality client over the SDK-governed HTTP client."""
    return Api(_http())
