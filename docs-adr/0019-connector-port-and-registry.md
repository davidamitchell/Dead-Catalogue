---
title: "ADR-0019: Connector port owned by the core, with a configured registry"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. Implements the boundary decided in [ADR-0018](0018-connector-per-source-common-stage.md), which the code did not yet honour: the pipeline imported each source by name.

Amended in part by [ADR-0027](0027-shows-only-recordings-removed.md) on 2026-12-14: there is one kind of connector; the `recordings` kind, `new_dates`, the matching rules and the label and recording ids on `ShowRef` (points 2 and 4) are removed.

## Context

`src/pipeline.py` imported the three sources, fixed their order, and called each with a different signature. `src/matching.py` imported one source's `Event` type. Adding a source meant editing the core, so ADR-0018's claim that a source is added without touching the common stage was false.

## Decision

1. The core defines the contract in `src/connector.py`: `Connector` (`source_id`, `kind`, `new_dates`, `read`), `Period`, `ShowRef`, `Stored`, `ReadContext`, `Batch`. Connectors import the core; the core imports no connector (dependency inversion).
2. `ShowRef` is the one cross-connector description of a show: source, date, show number, act name, label, linked recording ids. Matching rules work on `ShowRef` only and report the linking source by its id.
3. `config/sources.yaml` lists the connectors in order. Each entry has an `id`, a `factory` as `module:function`, a `reader` (`remote` or `local`) and free-form `options`. `src/registry.py` imports the factory from the text.
4. The pipeline runs `shows` connectors first in configured order, each seeing earlier shows, then `recordings` connectors seeing all shows. A recordings connector reports which dates have something new through `new_dates`; shows connectors use that to skip stored pages. `None` means unknown, so nothing is skipped.
5. What is already stored reaches connectors as `Stored`, keyed by source id. The core gives the keys no meaning.
6. A factory rejects a reader it does not implement. Switching a source between `local` and `remote` is a configuration change once the local reader exists (ADR-0016).
7. A test fails if any module directly under `src/` imports `src.sources`, and a fake connector is run through the pipeline with no core edit.

## Consequences

### Positive

- **POS-001**: A source is added by a module and a configuration entry.
- **POS-002**: The core is testable with fake connectors and no network.

### Negative

- **NEG-001**: Factories are named by string, so a typo is found when the registry builds, not at import time. Validation reports the entry.
- **NEG-002**: The unattached-reason text changed to a per-date show count, so existing stored reasons differ from new ones until reloaded.
- **NEG-003**: `config/acts.yaml` held one source's selection fields per act. Resolved by the amendment below.

## Alternatives Considered

### Entry-point plugin discovery

- **ALT-001**: **Description**: Discover connectors from installed package metadata.
- **ALT-002**: **Rejection Reason**: Order and enablement still need configuration, and the project is a single package; a named factory is simpler.

### A base class

- **ALT-003**: **Description**: Connectors inherit from an abstract class.
- **ALT-004**: **Rejection Reason**: A structural `Protocol` lets connectors, including test fakes, satisfy the port without importing a base.

## Amendment (2026-12-13): no source name in core

Decision 1 is extended. A connector is built with its own `options` and is not handed the core configuration (`ReadContext` has no `config`). One source's act selection and categories moved from `config/acts.yaml` into that source's `options`. A connector module may offer `song_identity(ref)`, which the registry hands to the core so it stores song ids without parsing a source's references. The one source the core owns, the curated `catalogue`, has a single named constant. A test fails if a core module or core configuration contains a connector's id, module name or web host.

Further amendment (2026-12-13): every factory is called as `create(source_id, reader, options, act_names)`, where `act_names` maps each act id in `config/acts.yaml` to its name. A connector names a show's act as the catalogue does, and a factory rejects an option that names an act the catalogue does not hold. The song identity is passed to the store by the entry points; the store imports no registry. The shared building blocks split by reason to change: row shapes and merging are in `src/dataset.py`, options helpers and the `ShowsConnector` base are in `src/connector_kit.py`. The source-name test also finds each connector's URL path prefixes (for example `/songs/`) in core modules and core configuration; it does not look for identifier formats or query keys.

## References

- **REF-001**: [`docs/architecture.md`](../docs/architecture.md), [ADR-0016](0016-local-seed-then-source-by-configuration.md), [ADR-0018](0018-connector-per-source-common-stage.md).
