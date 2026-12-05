---
title: "ADR-0007: No MCP servers configured"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "agents", "tooling"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

## Context

The scaffold copied an MCP server set (fetch, sequential-thinking, time, memory, git, filesystem, GitHub) from the Research repo, which uses them for open-ended research. Phase 1 here is deterministic collection with parsers, and agents already have file, git, shell, and web tools built in. The copied set had never been run, needed Node and three extra Python packages, and its GitHub entry needed a personal access token that is not available.

## Decision

We will configure no MCP servers. `.mcp.json`, `.github/mcp.json`, `.env.example`, the `mcp-server-*` dev dependencies, and the devcontainer Node feature are removed. Add a server only when a backlog item names a task that needs it.

## Consequences

### Positive

- **POS-001**: Fewer moving parts to verify, install, and keep working.
- **POS-002**: No token or other secret is needed to develop in this repo.
- **POS-003**: The devcontainer builds faster without Node and three extra packages.

### Negative

- **NEG-001**: A later task that wants an MCP server has to add and verify the config then.
- **NEG-002**: This repo differs from Research, so agent setup is not identical across repos.

## Alternatives Considered

### Keep the Research set

- **ALT-001**: **Description**: Leave the copied MCP configuration in place.
- **ALT-002**: **Rejection Reason**: Nothing in phase 1 uses it, and it adds unverified setup and a token requirement.

### Keep only the servers that need no key

- **ALT-003**: **Description**: Drop the GitHub entry and keep the rest.
- **ALT-004**: **Rejection Reason**: Without a named need, the remaining servers are still unverified setup with no consumer.

## Implementation Notes

- **IMP-001**: Dependencies and devcontainer features are removed in the same change as the config files.
- **IMP-002**: A future server is added with a backlog item that states the need and an ADR if it changes how agent configuration is delivered.
- **IMP-003**: Success criterion: `make dev-install` and the devcontainer build need no Node, no MCP package, and no `.env`.

## References

- **REF-001**: `BACKLOG.md` item W-0003, which no longer covers MCP.
- **REF-002**: Research repo `.mcp.json`, the source of the original set.
