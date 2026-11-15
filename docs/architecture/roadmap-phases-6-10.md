# SUMMIT implementation notes: Phases 6–10

This document records the second product-development increment. It describes the features actually added and distinguishes them from operational work that still requires a real deployment environment.

## Phase 6 — Practice experience

- Practice answers now pause for feedback before the next question. The response includes correctness, the correct answer, the technique explanation and ordered solution steps.
- A running session can be restored after a page reload by loading the owned session and requesting its pending question.
- Session expiry remains authoritative on the backend.

## Phase 7 — Progress

- Authenticated users have a learning profile with a daily goal and preferred session duration.
- The progress endpoint aggregates answered questions, accuracy, practice streaks, seven-day activity, technique-level results and lesson completions.
- Technique levels are explicitly indicative signals based on attempt count and accuracy; they are not validated psychometric mastery scores.
- Recommendations favour a technique that has not been revisited for at least three days; otherwise they favour the least accurate practised technique, or suggest a first available technique when the user has no history.
- Personal best score and best single-session accuracy are calculated from recorded attempts.

## Phase 8 — Product experience

- New accounts are offered a lightweight onboarding flow to choose a daily practice target and preferred session duration.
- Learn pages can record lesson completion for authenticated users.
- The Progress page exposes goals, practice history, achievements and skill breakdown. Guest users can still browse lessons and practise, but their history is not synchronised to an account.

## Phase 9 — Adaptive features

- A deterministic daily challenge selects a technique-specific generator for the current UTC date.
- Mixed-technique sessions gently favour the least accurate technique observed so far, with some random variation to preserve variety.
- A simple three-day revisit prompt provides a lightweight spaced-review cue; it is not a full scheduling algorithm.
- Custom technique selection remains available to authenticated users.
- A generative AI tutor is not included: no model provider, moderation design, privacy boundary or mathematical verification layer is configured in this repository.
- Adaptive question difficulty, spaced-repetition scheduling, and formal placement assessment remain future work.

## Phase 10 — Production preparation

- Added production Dockerfiles, a production Compose file, an Nginx SPA/API proxy, health checks, security headers, backup script and deployment guide.
- Added a scheduled dependency-audit workflow and Dependabot configuration.
- These files provide a deployment baseline. They do not provision a host, TLS certificates, off-site backups, alerting, managed secrets, or a tested restore process.

## Data changes

Migration `20261115_01` adds `learning_profiles` and `lesson_completions`. Existing sessions, problems, users and prior migrations are retained. Apply it through `alembic upgrade head`; the development Compose entrypoint already applies migrations on startup.
