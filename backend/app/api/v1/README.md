# Versioned API modules

`health.py` verifies database readiness. `auth.py` implements account registration, sign-in, bearer-token current-user lookup, and sign-out. Every future protected route must declare `Depends(get_current_user)` from `app.api.dependencies` and apply authorization to its resources. Add repository, indexing, assistant, analysis, dependency, testing, review, and analytics routers when their services and authorization requirements are implemented. Keep unimplemented endpoints out of the OpenAPI contract.
