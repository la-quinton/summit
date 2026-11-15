# SUMMIT architecture overview

## Product purpose

SUMMIT is a mental-mathematics learning and practice application. Its educational direction is informed by *Secrets of Mental Math* by Arthur Benjamin and Michael Shermer. The book is the source for the product's learning principles and topic map; it is not a source to copy wholesale into the application.

The product should teach a learner how to think through a calculation, not only whether a final answer is correct.

## Educational principles that shape the software

The book repeatedly demonstrates these ideas:

1. **Teach a method before drilling it.** Introduce a mental strategy, explain why it works, demonstrate it, then give the learner a chance to try it.
2. **Break complex calculations into manageable steps.** The learner should be able to practise intermediate reasoning, not only enter a final number.
3. **Prefer mental-calculation strategies where appropriate.** For example, the book emphasises left-to-right calculation for many operations.
4. **Show more than one valid approach when the technique allows it.** The book explicitly explores creative alternatives for multiplication.
5. **Build fluency through practice.** Exercises should progress from approachable examples to more demanding ones, with explanations and answer checking.
6. **Make the experience engaging.** Quick wins and surprising calculations can create motivation, but should reinforce understanding rather than replace it.

These are product principles, not a requirement to reproduce the book's prose, diagrams, exact questions, or exercise sets. SUMMIT should use original explanations and original exercise data while teaching the underlying mathematical ideas.

## Curriculum direction

The book's contents provide a useful high-level sequence for the learning roadmap:

- Quick tricks and approachable calculations
- Mental addition and subtraction
- Basic multiplication
- Intermediate multiplication
- Mental division
- Estimation
- Pencil-and-paper methods
- Number memorisation
- Advanced multiplication
- Mathematical magic

The sequence is a guide, not a rigid prerequisite graph. Some techniques can be introduced as optional challenges or revisited in mixed practice.

## Architectural implications

The current application has a `techniques` package that generates arithmetic questions, and session services that choose one of those generators. That is a useful starting point, but a generator is not the same thing as a lesson or a mental-math method.

As SUMMIT evolves, keep these concepts distinct:

- **Topic:** a broad area such as addition, multiplication, division, estimation, or number memory.
- **Technique:** a named mental strategy, including its conditions for use and its reasoning.
- **Lesson:** the learner-facing explanation, examples, and guided walkthrough for a technique.
- **Exercise template:** a rule for creating valid questions at a defined skill level.
- **Exercise attempt:** the learner's response, timing where appropriate, and correctness.
- **Practice session:** a collection of attempts under a chosen duration or practice goal.
- **Progress:** evidence of practice and demonstrated fluency over time.

A technique may have several exercise templates. A lesson may teach a technique before the learner enters a practice session. A practice session may mix previously learned techniques without owning the teaching content itself.

## Proposed application boundaries

Keep the backend as a modular monolith:

- `core`: configuration, security, database connections, and shared infrastructure.
- `modules/learning` (future): curriculum, topics, technique definitions, lesson content, and worked examples.
- `modules/practice` (future): exercise generation, attempts, practice sessions, scoring, and progress events.
- `modules/auth` (future): registration, login, identity, and access rules.
- `modules/stats` (future): learner-facing summaries derived from practice history.
- `shared`: genuinely cross-cutting types and utilities only.

Do not create empty feature packages just to match this diagram. Introduce a module when its behaviour and ownership are clear. Existing `techniques`, `sessions`, and `stats` code can be migrated gradually.

On the frontend, organise by learner-facing feature when the code grows: learning, practice, authentication, and progress. Keep truly reusable UI and API infrastructure in `shared`.

## Dependency rules

1. HTTP routers depend on application services, not on UI or database implementation details.
2. Application services coordinate use cases and may depend on domain rules and persistence abstractions.
3. Domain rules do not import FastAPI, SQLModel, HTTP request/response objects, or frontend code.
4. Exercise generation must be deterministic when a test supplies a seed or explicit parameters.
5. A learner-facing API response must never expose a correct answer before the learner is meant to see it.
6. Progress and scoring should be based on recorded attempts, not on client-submitted score values.
7. Migrations are part of the production data contract and must be preserved and reviewed.

## Current implementation notes

The current `techniques_registry` is mainly organised by arithmetic shape (for example, two-digit addition and two-by-one multiplication). The book teaches specific strategies (for example, left-to-right addition, special multiplication patterns, estimation, and number mnemonics). The architecture should eventually represent both: the learning technique and the exercise generator used to practise it.

The current session/problem persistence can remain in place during the first infrastructure refactor. We should not redesign the curriculum database schema until the learning and practice domain concepts have been mapped carefully.

## Delivery approach

Evolve the existing code in small, reviewable changes. Preserve current API behaviour unless a change is required for correctness or security. For each migration:

- establish a baseline;
- make one coherent change;
- run relevant tests and builds;
- inspect the diff;
- document any intentional behaviour change.

## Implemented foundation and curriculum (2026-11-15)

The current implementation now exposes a read-only curriculum API at `GET /api/v1/curriculum` and technique detail at `GET /api/v1/curriculum/techniques/{technique_id}`. Curriculum entries distinguish topic, named strategy, lesson steps, worked examples, learning objective, prerequisite references, difficulty, tags, and the generator used for practice. The frontend now includes a public Learn area with topic navigation, technique lessons, worked examples, common-mistake guidance, prerequisite hints, and a direct link into practice. The initial strategy catalogue contains original material for make-the-next-ten addition, left-to-right addition, subtraction compensation, distributive multiplication, multiplying by eleven, near-base multiplication, doubling/halving, squares ending in five, factor-based division, rounding estimation, multiplying by five, squares near fifty, digit sums, and a lesson-only number-chunking strategy.

The existing twelve arithmetic-shape generators remain available under their original names for API compatibility. The new strategy generator registry is separate. A session can practise either a legacy generator name or a curriculum technique ID. This prevents a question shape (for example, two-digit addition) from being confused with the mental strategy being practised.

Newly generated problems persist their strategy ID, generation timestamp, explanation, and solution steps. The next-problem API deliberately returns no answer. The answer and worked feedback are returned only after submission; completed-session history reveals the answer only for submitted problems. The next-problem endpoint is idempotent while a question is unanswered, so retries do not silently create extra attempts. A partial unique database index enforces one pending problem per session under concurrent requests, and conditional answer updates prevent a duplicate submission from incrementing the score twice. Generated questions carry difficulty and skill tags; repeat questions are avoided within a session.

Session access is owner-scoped. Guest sessions can be accessed through the guest flow, and authenticated sessions only by their owning account. Supplying an invalid bearer token is an authentication error rather than a fallback to guest access. The account deletion endpoint removes the user's sessions and their problems before deleting the user record. Email lookup is case-normalised and a functional unique index protects case-insensitive uniqueness under concurrent registrations.

## Database migration and local startup

Migration `7b5f2a91c6d3` adds the per-problem strategy and worked-solution metadata. The development Compose backend now waits for PostgreSQL health, applies Alembic migrations, and then starts FastAPI. `/health` is a liveness check; `/health/ready` checks database connectivity.

The project-level `.env.example` contains local-development values only. Production startup rejects the known development secret, weak secrets, local database credentials, non-PostgreSQL database URLs, wildcard/empty CORS origins, and localhost CORS origins.

## Validation status for this delivery

The Python source compiles and the new strategy generators were exercised with 1,000 random samples each during implementation. Full backend pytest execution and PostgreSQL migration/integration tests could not be run in the current build environment because required Python packages (including SQLModel, SQLAlchemy, Alembic, and python-jose) are not installed and outbound package installation is unavailable. Frontend tests/build and Docker Compose validation were likewise not run in this environment. These are explicitly outstanding verification steps, not reported as passing.
