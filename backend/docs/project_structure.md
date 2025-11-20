# FastAPI Project Structure (SOLID Principles)

This document outlines a recommended FastAPI project structure following SOLID principles, separating concerns by modules and maintaining a clean architecture.

THE BELOW ARCHITECUTRUE IS PURLEY AN EXAMPLE BUT STRUCTURAL PRINCIPLES SHOULD ALWAYS BE FOLLOWED STRICTLY
---

## Project Tree

```
fastapi_app/
├── app/
│   ├── main.py               # FastAPI app instance, include routers
│   ├── config.py             # Config & environment variables
│   ├── users/
│   │   ├── models.py         # ORM or Pydantic models for Users
│   │   ├── schemas.py        # Input/output validation
│   │   ├── repository.py     # UserRepository: DB access
│   │   ├── service.py        # UserService: business logic
│   │   ├── router.py         # User endpoints
│   │   └── utils.py          # Helper functions (password hashing, etc.)
│   ├── patients/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── repository.py     # PatientRepository: DB access
│   │   ├── service.py        # PatientService: business logic
│   │   ├── router.py         # Patient endpoints
│   │   └── utils.py
│   ├── appointments/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── repository.py     # AppointmentRepository: DB access
│   │   ├── service.py        # AppointmentService: business logic
│   │   ├── router.py         # Appointment endpoints
│   │   └── utils.py
│   └── shared/
│       ├── email_service.py  # Shared email logic
│       ├── logger.py         # Logging utility
│       └── cache.py          # Cache clients (Redis, etc.)
├── tests/
│   ├── __init__.py
│   ├── test_users.py
│   ├── test_patients.py
│   └── test_appointments.py
├── requirements.txt
└── README.md
```

---

## Principles Applied

1. **Single Responsibility (SRP)**

   * Each file/module handles one specific concern.

2. **Open/Closed (OCP)**

   * Modules can be extended without modifying existing code.

3. **Liskov Substitution (LSP)**

   * Repositories or services can be swapped with mocks or alternative implementations.

4. **Interface Segregation (ISP)**

   * Services and repositories expose only relevant interfaces.

5. **Dependency Inversion (DIP)**

   * Services depend on abstractions (repositories/interfaces) via FastAPI's dependency injection.

---

## Flow Example

**User request:**

```
Client -> User Router -> User Service -> User Repository -> Database
```

* Router: handles HTTP request/response.
* Service: business rules and logic.
* Repository: interacts with DB.

---

## Notes

* Each domain (users, patients, appointments) is self-contained.
* Shared utilities (logging, email, cache) are in a `shared/` folder.
* Dependency injection avoids global singletons and supports SOLID design.
* Tests mirror the structure for easy testing of modules independently.
