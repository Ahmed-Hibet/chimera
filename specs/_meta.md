# Chimera Specifications – Metadata

## Purpose

This directory contains executable specifications that define Chimera's behavior, architecture, and integration patterns. These specifications encode intent in a machine-readable format and serve as the source of truth for implementation, testing, and governance.

## Specification Structure

### `_meta.md` (This File)
Defines the purpose, structure, and maintenance guidelines for all specifications.

### `functional.md`
Describes what Chimera does from a user and business perspective:
- Agent roles and responsibilities
- Workflow definitions
- Human-in-the-loop routing rules
- Content generation requirements
- Engagement management behaviors

### `technical.md`
Defines how Chimera is implemented:
- System architecture components
- Data models and schemas
- API contracts
- MCP server requirements
- Database schemas and access patterns
- Performance and scalability requirements

### `openclaw_integration.md`
Specifies how Chimera participates in agent social networks:
- Capability metadata schemas
- Task contract formats
- Economic endpoint definitions
- Discovery and coordination protocols

## Specification Principles

1. **Executable Intent**: Specifications should be structured such that they can be validated programmatically where possible.

2. **Single Source of Truth**: These specifications override any implementation details. Code must align with specs, not vice versa.

3. **Governance Through Specs**: Judge agents validate outputs against these specifications. CI/CD pipelines enforce spec compliance.

4. **Versioning**: Specifications are versioned. Breaking changes require explicit migration paths.

5. **Completeness**: Each specification must be complete enough to enable independent implementation by a different team.

## Maintenance

- Specifications are updated when architectural decisions change or new requirements emerge.
- All changes must be reviewed and approved before implementation.
- Specifications are tested through automated validation and manual review processes.

## Relationship to Architecture Strategy

These specifications operationalize the architectural decisions documented in `research/architecture_strategy.md`. The architecture strategy explains *why* decisions were made; these specifications define *what* and *how* those decisions are implemented.

## Version

**Current Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Initial specification
