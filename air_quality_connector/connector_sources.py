"""Declared data sources: typed data the SDK reads with `load_declaration`.

This connector declares no ingest stream. The SDK's geospatial resolver
(`scion_sdk.geospatial.resolve_ontology_class`, SCION-SOURCE-INGEST-R018)
accepts only the twenty geospatial-v1 classes, and air-quality observations
have no class there: they stay environment-v1 territory — an observation of
atmospheric quality at a place and time — and that module keeps its single
declaring class. The connector never redeclares it, and the rollup seam is
named, not forced (CONN-AIR-QUALITY-CONNECTOR-R002). The served reads carry their
licence terms (the OpenAQ terms; the originating network's licence named
per station) and provenance on the evidence spine per the mapping contract's
rule 5. Bounded sweeps and durable receipts are the SDK source lifecycle
(SCION-SOURCE-INGEST-R001); the connector holds no retention code of its own.
See the binding contracts: medulla
specs/geospatial-world-model/contracts/connector-geospatial-mapping.md and
scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.
"""

SCHEMA_VERSION = 1

SOURCES = ()
