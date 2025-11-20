# Claude Code: Reusable Plan Mode Template

This is a reusable Plan Mode document for Claude code generation. It is designed to be **preloaded before each code generation** to ensure clarity, context, and proper structure. It also optionally supports defining data structures.

ALWAYS ASK THE QUESTIONS SPECIFIED IN ORDER TO FILL OUT THIS TEMPLATE.

---

## 1. Feature / Function Summary

* **Feature Name:**
* **Description:**
* **Goal / Purpose:**

## 2. Inputs & Outputs

* **Input:**

  * Type / Description
* **Output:**

  * Type / Description

### Optional Data Structures

* **Data Structure:**

  * Fields:

    * field_name: type - description
  * Notes:

## 3. Dependencies

* Other modules, services, or utilities required
* Example:

  * Database repository
  * Shared utilities (email, logger etc)

## 4. Constraints / Rules

* Coding style: refer to docs/project_structure.md
* Security / performance rules
* Documentation requirements (docstrings, type hints)

## 5. Steps / Algorithm

* Step-by-step procedure to implement the feature

1.
2.
3.

...

## 6. Edge Cases / Exceptions

* Possible errors or exceptions to handle
* Example:

  * Duplicate entries
  * Invalid input
  * Service unavailable

## 8. Output Format / Style

* Folder placement / module naming
* Commenting / docstrings / type hints
* Code readability and maintainability

## 9. Optional Notes

* Security considerations
* References / links to documentation or patterns
* Versioning / backwards compatibility notes

---

> **Usage:**
>
> 1. Fill in the template with the feature context.
> 2. Preload it before every code generation request.
> 3. Include optional data structure definitions for complex models.
> 4. Claude can then generate code that is modular, testable, and aligned with the overall architecture.
