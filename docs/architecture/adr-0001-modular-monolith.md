# ADR 0001: Evolve SUMMIT as a modular monolith

- **Status:** Accepted
- **Date:** 2026-11-15

## Context

SUMMIT currently consists of a Vue frontend and a FastAPI backend backed by SQLModel and PostgreSQL. The project is early enough to improve its boundaries without replacing its working technology choices.

The product's educational purpose is to teach and practise mental-mathematics techniques informed by *Secrets of Mental Math*. This will require clear ownership of learning content, technique definitions, exercise generation, practice attempts, and learner progress.

## Decision

Keep the existing stack and evolve the backend as a modular monolith. Establish a small `core` package for shared infrastructure first. Move feature behaviour into cohesive modules incrementally as the domain becomes clearer.

Keep the frontend feature-oriented as it grows. Do not introduce microservices or a broad rewrite.

## Consequences

- Existing deployments, API contracts, and database migrations can be preserved during the first refactors.
- Features can evolve independently behind clear internal boundaries.
- The learning model can grow beyond generic arithmetic generators without coupling lesson content to practice-session persistence.
- Some transitional import facades may remain temporarily while modules are migrated.
- New abstractions must solve a demonstrated ownership or testing problem; avoid architecture for appearance.
