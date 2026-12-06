# air-quality-mcp

MCP connector for the OpenAQ air-quality observations. The SDK serves
everything over MCP: tools, prompts, skills, ontology resources and the
data-source declaration (`connector://resources`).

    pip install air-quality-mcp
    air-quality-mcp --transport stdio

Settings: `AIR_QUALITY_BASE_URL` — the OpenAQ v3 base (e.g.
`https://api.openaq.org`) and `OPENAQ_API_KEY` — the free private-account
key OpenAQ v3 requires (GEV reads the same endpoints through a local proxy
with that key; the SDK sends it as the `X-API-Key` header).

The EEA European Air Quality Index bands and the US EPA AQI breakpoints are
static reference data — no runtime read from the EEA or the EPA — bundled as
JSON documents in the package and served as read tools beside the
observations; `air_quality_mcp/tools.py` declares the same documents as MCP
data resources, so the connector accounts for its whole surface with at least
one declared data resource. AQI computation is not the connector's job: the
connector serves the raw observations and the reference facts, and the index
is computed engine-side from the EPA breakpoints.

Air-quality observations have no class in the medulla geospatial-v1
vocabulary — they stay environment-v1 territory — so the connector declares
no ingest stream, never re-declares a domain class, models air quality only
(never people), and leaves bounded sweeps, durable receipts and the
retention window to the SDK and the engine. Licences ride the evidence
spine: the OpenAQ terms, with the originating network's licence named per
station; the EEA bands are CC BY 4.0; the EPA breakpoints are U.S. public
domain. See `specs/air-quality-mcp/`.
