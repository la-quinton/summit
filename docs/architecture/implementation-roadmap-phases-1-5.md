# SUMMIT implementation record — Phases 1–5

Date: 2026-11-15

## Phase 1 — Stabilisation and reliability

- Centralised settings, database engine/session dependency, and application logging under `app/core`.
- Added production configuration checks and a project `.env.example`.
- Added liveness and database-readiness endpoints.
- Updated development Compose startup to wait for PostgreSQL, apply Alembic migrations, and then start the API.
- Added/expanded API and domain tests for the new behaviour.

## Phase 2 — Authentication and session boundaries

- Enforced guest-versus-account ownership for session reads, next-problem generation, and answer submission.
- Invalid optional bearer tokens now return 401 instead of being treated as guest requests.
- Removed answer leakage from the next-problem response and from unfinished problem history.
- Added an idempotent pending-question fetch to prevent duplicate unanswered problems on retries.
- Added password length/byte-size validation, case-normalised email handling, and race-safe duplicate registration handling.
- Added authenticated account deletion with explicit deletion of dependent practice data.
- Added server-side session duration and technique validation.

## Phase 3 — Architecture and maintainability

- Preserved the FastAPI/SQLModel/PostgreSQL and Vue/Vite/Pinia stack.
- Kept compatibility with the existing twelve arithmetic-shape generators.
- Separated the new curriculum catalogue and strategy generators from the legacy arithmetic-shape registry.
- Kept database changes in an additive Alembic migration.
- Added implementation documentation and explicit API contracts around the new curriculum and feedback data.

## Phase 4 — Curriculum foundation

- Added topics, technique definitions, lesson steps, objectives, explanations of why methods work, worked examples, prerequisites, difficulty labels, and skill tags.
- Added original content for multiple addition, subtraction, multiplication, division, estimation, squares, number-memory, and mathematical-pattern techniques.
- Added curriculum list and technique-detail endpoints.
- The number-chunking entry is lesson-only; it is not incorrectly presented as a numeric arithmetic generator.

## Phase 5 — Exercise engine

- Added ten-plus technique-specific generators that return question, answer, technique ID, explanation, and solution steps.
- Preserved existing legacy generator identifiers.
- Allowed practice sessions to select either legacy generator names or curriculum technique IDs.
- Persisted solution metadata per generated problem.
- Added random-sample arithmetic consistency checks for the new generators.

## Verification limits

`compileall` passed. Each strategy generator produced 1,000 valid sample problems with arithmetic consistency checks during implementation. The full pytest suite, frontend build/tests, PostgreSQL migration run, and Docker Compose runtime were not executable in the current environment because backend dependencies were absent and package installation/network access was unavailable. Those checks must be run in a dependency-enabled environment before deployment.

## Remaining work within or adjacent to these phases

This delivery establishes the core of Phases 1–5; it does not mean every item in the original extensive roadmap is finished. In particular:

- The frontend has a first working curriculum/lesson area, but a full feature-oriented frontend reorganisation is intentionally deferred until more learning and practice screens exist.
- Difficulty is classified and stored with generated problems, but per-session difficulty scaling and adaptive difficulty selection are not yet implemented.
- Worked solutions are generated and returned after submission, but the practice screen does not yet pause to teach that feedback between every question, and intermediate learner-entered working is not captured or graded.
- Lesson completion, interactive knowledge checks, and learner mastery/progress tracking belong with the later progress phase.
- Dependency vulnerability scanning was not run because this environment had no network access; dependency versions were reviewed and the malformed requirements entry was corrected.
- The full backend tests, PostgreSQL migration, frontend tests/build, and Docker Compose startup are wired into the added CI/development workflows but still need an actual dependency-enabled run.

The new migration creates a case-insensitive unique email index. If an existing database already contains accounts whose email addresses differ only by case, those records need a deliberate manual resolution before applying the migration; the migration will not silently merge accounts.
