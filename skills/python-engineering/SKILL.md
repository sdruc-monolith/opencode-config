---
name: python-engineering
description: Python engineering for planning, implementation, refactoring, and review of .py files, pyproject.toml, and data pipelines. Use for package organization, reusable Python architecture, schema contracts, testing, or choosing between built-ins, pandas, Polars, NumPy, PyArrow, and DuckDB.
---

# Python Engineering

Build maintainable Python systems with pragmatic object-oriented design and workload-appropriate libraries. Inspect the repository before choosing an architecture, dependency, or tool. Treat the existing codebase as a compatibility constraint, not automatically as an architectural authority.

Preserve public APIs, behavior, data contracts, naming vocabulary, and operational tooling. Follow existing patterns when deviation would create local inconsistency, incompatible abstractions, or disproportionate migration cost. Apply this skill to new or substantially changed boundaries where it provides a clear benefit. Refactor existing code only when needed for correctness, maintainability, performance, or testability, and keep the scope proportional to the requested change.

## Workflow and References

Use this skill for Python decisions within the current task. Use `plan` for substantial planning, `implement` to execute an agreed change, and `verify` for a completion audit; a small edit does not require a full workflow.

Inherit the calling workflow's scope, role, permissions, and file ownership. During planning, propose implementation and tests without applying them unless implementation is authorized. During implementation, make and verify the authorized Python changes. During a read-only review or audit, inspect and run non-fixing checks, then report needed tests, repairs, formatting, or baseline changes without editing source or tests. A delegated worker stays within its brief; this skill does not expand its assignment.

Load the following references only when their branch applies:

- [Data pipelines](references/data-pipelines.md): planning or changing ingestion, joins, schemas, storage, incremental processing, or rerun/recovery behavior.
- [Testing](references/testing.md): designing Python tests, regression repros, characterization tests, or dataframe/file-output assertions.
- [Performance](references/performance.md): investigating slowness or memory use, changing execution engines, or making performance claims.

## Extending Existing Code

- Before restructuring unfamiliar or weakly tested behavior, add focused characterization tests when they provide useful evidence about the affected contract. For reversible, low-impact changes, use proportionate existing checks rather than adding tests that merely mirror the edit. During a review, report missing meaningful coverage instead of writing tests.
- Avoid creating competing architectural patterns within one cohesive subsystem.
- Introduce SOLID boundaries at natural seams such as persistence, HTTP, filesystems, queues, clocks, and external services.
- Prefer adapters around legacy code over broad rewrites when compatibility must be preserved.
- Improve touched code when the improvement is low-risk and supports the requested change; avoid unrelated cleanup.
- An existing flat layout is not a reason to keep adding unrelated modules. Evolve the affected functionality into cohesive packages when responsibilities warrant it, preserving required public contracts and including relevant callers in the migration.
- Introduce DuckDB, pandas, Polars, or another dependency only when its workload benefit exceeds dependency, conversion, and migration costs.
- Preserve the project's package manager, formatter, linter, test runner, supported Python versions, and deployment constraints.
- Explain intentional deviations from established patterns and identify any follow-up migration that remains.

## Python Packages and Reuse

Make logical package organization and shared implementations the default for growing Python systems. Apply the language-independent organization and reuse requirements from `plan`, `implement`, and `verify` using Python's package and import mechanisms.

- For projects using a `src` layout, place importable code under `src/<package_name>/` and organize distinct domains/capabilities into subpackages. Respect an established alternative package layout while improving its internal organization.
- Keep Python packages, modules, tests, fixtures, and reusable scripts in the selected worktree's established layout. Never use `artifacts/`, plan/report directories, or external scratch paths as a home for deliverable Python code. Run checks against this worktree's package; do not use `PYTHONPATH`, `sys.path`, symlinks, or an editable install from another checkout to make misplaced code importable.
- Give modules and subpackages focused responsibilities and descriptive names. Keep CLI entry points and `__main__.py` thin, with reusable behavior in importable modules; a standalone script with one responsibility can remain a script.
- Use `__init__.py` for regular packages, following intentional namespace-package conventions where present. Keep initialization lightweight and expose a deliberate public API through explicit imports/re-exports; avoid wildcard exports and eager imports of entire subpackage trees.
- Search existing packages and established dependencies before adding a parser, validator, transformation, or storage operation. Consolidate shared behavior in the narrowest owning module and migrate the relevant callers instead of leaving competing implementations.
- Use functions and first-class callables for stateless reusable behavior, cohesive objects for owned state/lifecycles, and small `Protocol` interfaces when a real variation boundary benefits from structural typing. Parameterize genuine variation while retaining distinct business policies.
- Keep dependency direction explicit. Shared capabilities should not import the workflows that consume them; resolve circular imports through better ownership or dependency injection rather than routine import-time workarounds.
- When moving modules, update internal imports, intentional public re-exports, `pyproject.toml` package discovery and entry points, package-data paths, and tests as applicable. Preserve old public import paths with narrow compatibility shims when required; shims delegate to the authoritative implementation.
- Verify imports and entry points through the project's installed package workflow when packaging changes. Avoid `sys.path` manipulation or a special working directory that hides missing package inclusion.

Illustrative layout for a pipeline application, with regular-package `__init__.py` files omitted for readability:

```text
src/project_name/
    cli.py
    customers/
        models.py
        enrichment.py
    events/
        ingestion.py
        aggregation.py
    storage/
        parquet.py
        checkpoints.py
    validation/
        schemas.py
        keys.py
```

Choose names and boundaries from the actual domain. Create these packages only as their responsibilities exist; folder nesting alone does not establish modularity.

## Architecture

Prefer objects when behavior belongs to state, a lifecycle, or a domain concept:

- Model domain entities and value objects with focused classes.
- Use services for stateful workflows, external resources, or coordinated operations.
- Use `@dataclass` for typed records and value objects with light behavior; use `TypedDict` for an existing mapping-shaped contract that needs static typing without changing its runtime representation.
- Use Pydantic when runtime validation, serialization, or schema generation is required and fits the project's dependencies. Type hints and `TypedDict` alone do not validate external input.
- Express columnar contracts with the engine's schema or Arrow types. Keep bulk data columnar rather than converting every row into an object model solely for typing or validation.
- Define explicit interfaces with `Protocol` or abstract base classes when multiple implementations exist or a boundary needs isolation.
- Inject collaborators rather than constructing databases, clients, and repositories deep inside business logic.
- Keep resource ownership explicit with context managers and clear lifecycle methods.
- Prefer composition over inheritance. Use inheritance only for a genuine substitutable relationship.
- Keep classes cohesive and avoid god objects, static-method containers, speculative base classes, and Java-style ceremony.

Small stateless transformations, predicates, adapters, and module-level entry points may remain functions. Do not wrap logic in a class solely to satisfy an object-oriented style preference.

For pipelines, use objects to own resources, configuration, and stateful coordination where useful. Keep bulk transformations in SQL or dataframe expressions, or focused functions. Choose boundaries for meaningful ownership rather than a class for each pipeline stage.

When procedural code mixes state, policy, I/O, and transformation in one function, separate those responsibilities into cohesive domain objects and collaborators. Keep orchestration readable and move behavior close to the data or resource it governs.

## SOLID Principles

Apply SOLID pragmatically at architectural boundaries:

- **Single Responsibility:** Give each class one coherent reason to change. Separate domain policy, persistence, transport, parsing, and presentation when they evolve independently.
- **Open/Closed:** Add behavior through composition, strategies, registries, or interchangeable collaborators when variation is real. Do not build extension frameworks for hypothetical requirements.
- **Liskov Substitution:** Ensure implementations preserve the interface's behavior, accepted inputs, outputs, error semantics, and invariants. Do not use inheritance when subclasses need special-case checks or weaken guarantees.
- **Interface Segregation:** Prefer small, consumer-focused `Protocol` definitions over broad base classes. Define an interface where it is consumed and avoid requiring clients to depend on methods they do not use.
- **Dependency Inversion:** Keep domain logic dependent on abstractions and inject infrastructure such as databases, filesystems, HTTP clients, clocks, and queues. Concrete composition belongs at application entry points.

Use Python's structural typing and first-class callables where they provide the narrowest clear abstraction. Not every collaborator needs an interface, and not every function needs a class. Introduce abstractions when there are multiple implementations, a meaningful test boundary, independent change, or external I/O.

## Data Tool Selection

Do not default to Python loops and nested dictionaries for substantial tabular, analytical, or numerical work. Select tools according to the workload:

| Workload | Preferred tool |
| --- | --- |
| SQL-style joins, filtering, aggregation, window functions, CSV/JSON/Parquet scans, or larger-than-memory analytics | DuckDB |
| General in-memory tabular manipulation and broad ecosystem interoperability | pandas |
| Performance-sensitive dataframe pipelines, parallel execution, or lazy query plans | Polars |
| Dense numerical arrays, linear algebra, and vectorized numerical operations | NumPy |
| Arrow-native interchange, columnar schemas, and Parquet datasets | PyArrow |
| Small collections, simple control flow, or standard protocol implementation | Python built-ins |

Prefer SQL, vectorized expressions, dataframe operations, and bulk APIs over row-by-row Python loops. Push projections and filters into scans or queries, avoid unnecessary materialization, and preserve columnar formats between compatible tools.

Do not load a large dataset into pandas merely because pandas is familiar. Consider DuckDB or Polars when data size, joins, aggregation, memory use, or repeated scans matter. Conversely, do not add a dataframe engine for a tiny one-pass collection operation that is clearer with built-ins.

Treat the table as a starting point, not a mandate to migrate engines. Account for established dependencies, where the data already lives, execution capabilities, and conversion costs. Reuse an existing database's suitable query path rather than copying data into a local engine by default. Larger-than-memory execution depends on the operators, engine/version, and spill resources; verify it for the actual workload.

Before implementing a pipeline, establish row grain, input/output schemas, keys, duplicate and null policies, join cardinality, ordering guarantees, and failure/rerun behavior. Preserve these contracts across engine changes; pandas, SQL, and other engines can differ on null-key joins, aggregation, ordering, and type coercion.

## Dependency Decisions

Before adding a package:

1. Inspect `pyproject.toml`, lockfiles, imports, supported Python versions, and the project's package manager.
2. Reuse an established dependency when it is suitable.
3. Confirm the package solves a concrete correctness, performance, interoperability, or maintainability need.
4. Add the smallest appropriate runtime or development dependency with the existing package manager.
5. Update the lockfile when the project tracks one.
6. Avoid introducing overlapping dataframe or validation libraries without a clear benefit.

Packages may be added without asking when the benefit is concrete and the change follows project conventions. State the reason in the final summary. Do not claim a package is faster without evidence appropriate to the workload; benchmark representative data when performance drives the decision.

## Implementation Standards

- Use modern type hints and make public boundaries explicit.
- Represent structured data with typed models instead of loosely shaped dictionaries passed across layers.
- Keep domain logic separate from CLI, HTTP, persistence, and dataframe formatting concerns.
- Prefer iterators or streaming APIs when full materialization is unnecessary.
- Avoid repeated dataframe copies, `iterrows()`, `apply(axis=1)`, and Python callbacks in hot paths when vectorized or SQL alternatives exist.
- Use parameterized SQL and keep query construction safe.
- Preserve null, timezone, decimal, categorical, and schema semantics during conversions.
- Handle errors at meaningful boundaries; do not broadly catch exceptions and silently continue.
- Use logging rather than `print` for application diagnostics.
- Keep APIs narrow and names domain-specific.
- Do not use development-plan titles, IDs, task numbers, or planning-phase labels in package, module, class, function, variable, fixture, or test names. For example, use `ModelImporter`, `import_models`, and `test_import_rejects_duplicates`, not `Plan018Importer`, `plan_018_import_models`, or `test_plan_018_t02`.
- Keep development-plan references in planning documents, progress tracking, and handoffs. Python comments, docstrings, and log/error messages should explain the behavior and rationale without referring to a plan name, number, or task.
- Optimize after identifying the relevant workload, but avoid obviously inefficient algorithms and data movement from the outset.

## Verification

- Test behavior through public interfaces rather than private implementation details.
- Select unit tests for domain behavior and integration tests for database, file-format, and dataframe boundaries according to the changed contract and risk. Use existing checks for reversible, low-impact edits rather than adding implementation-mirroring tests.
- Use realistic fixtures for nulls, duplicate keys, type coercion, empty inputs, and large-enough data to exercise the selected execution path.
- Run the project's relevant formatting, lint, type, and test checks using its existing commands. In a read-only review, use formatter/linter check modes and report missing coverage without adding tests; report a blocked check if no non-fixing alternative exists. Apply fixes only within an authorized implementation workflow.
- For performance changes, compare representative before-and-after timing and memory use when feasible.
- When a persisted dataset is the output contract, read it back through the real format/engine and assert schema and values. Compare unordered results while preserving duplicate multiplicity unless order is part of the contract.
- Base expected results on independently worked examples or explicit invariants. Validate correctness before interpreting benchmark results, and label unavailable runtime or performance evidence as unverified.

## Review Checklist

When reviewing Python code, check:

- Whether domain behavior and state have clear object ownership.
- Whether changed names, comments, docstrings, and runtime messages describe domain behavior without development-plan references, including in tests and fixtures.
- Whether functions have become procedural collections of unrelated responsibilities.
- Whether classes are cohesive rather than decorative wrappers.
- Whether modules have logical package ownership, shared behavior has one implementation, and relevant callers use it without circular dependencies or catch-all utility collections.
- Whether package discovery, public import paths, resource paths, and installed entry points remain correct after module moves.
- Whether all intended Python files belong to the selected worktree, are visible to Git rather than hidden by ignore rules, and are the files actually imported during verification.
- Whether SOLID boundaries reduce coupling without creating speculative abstractions or excessive indirection.
- Whether built-in loops duplicate operations better expressed by DuckDB, pandas, Polars, NumPy, PyArrow, or another established package already in the project.
- Whether conversions and materialization create avoidable CPU or memory costs.
- Whether a new dependency is justified and correctly declared.
- Whether typing, tests, resource lifecycles, and failure behavior cover the changed boundary.
- Whether pipeline grain, cardinality, schema evolution, and rerun/publication semantics are explicit and exercised where relevant.
