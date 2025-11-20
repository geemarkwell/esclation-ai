# SOLID Principles: Anti-Patterns / What Not to Do

This document outlines **common anti-patterns and practices to avoid** in a FastAPI project following SOLID principles. It is designed to be referenced in Plan Mode before code generation to ensure clean, maintainable, and testable code.

---

## 1. Architecture Violations

* Do NOT mix responsibilities:

  * No DB or business logic inside routers.
  * No business logic in models or utils.
* Avoid global state except for controlled singletons (e.g., DB connection, cache).
* Avoid circular dependencies between modules.

## 2. Coding Anti-Patterns

* Avoid long functions (>50–60 lines).
* Avoid deeply nested code (>3–4 levels).
* Do not hardcode values; use configuration or constants.
* Avoid duplicating code across modules.

## 3. Dependency Mistakes

* Do NOT directly instantiate concrete classes when an abstraction can be used.
* Avoid tight coupling between modules that prevents testing.
* Avoid circular imports between modules.

## 4. Testability Issues

* Do NOT include side effects in constructors or init methods.
* Avoid untestable code (e.g., logic embedded deep in router functions).
* Avoid tightly coupling business logic with I/O operations.

## 5. Naming & Style

* Avoid vague names (e.g., `doStuff()`, `data1`).
* Do NOT ignore type hints, docstrings, or proper documentation.
* Avoid inconsistent naming conventions across modules.

## 6. Data / Security Mistakes

* Do NOT expose sensitive data in API responses.
* Avoid unvalidated or unsanitized input for database operations.
* Do NOT skip error handling or exception management.
* Avoid hardcoding secrets (API keys, passwords) in code.

---

## Usage

* Reference this document in Plan Mode prompts:

  ```
  Coding style: Follow SOLID principles, separate routers/services/repositories.
  Do NOT:
  - Put DB logic inside router functions
  - Mix business logic into models or utils
  - Create global state except controlled singletons
  - Hardcode values
  - Ignore type hints or docstrings
  ```
* Ensures generated code avoids anti-patterns and stays maintainable.
