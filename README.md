# TOOL-H (experimental)

An unfinished Flask-based utility combining system information, a local network-discovery experiment, password checks, report generation, and an optional AI integration.

> **Security warning:** this repository is not safe for public or internet-facing deployment in its current state.

## Current implementation risks

The current application has important security gaps that must be addressed before it is exposed to any other user:

- The Flask app binds to `0.0.0.0`, making it listen on all network interfaces.
- No authentication or authorization layer is visible in the current request flow.
- The home route triggers a network scan on page load.
- The scanner uses a hard-coded private network range.
- User-submitted form values are passed to helper functions whose validation and data-handling behavior must be reviewed.
- CSRF protection, request limits, safe error handling, and production deployment configuration have not been established.

## Safe status

Treat this as a local development experiment only. Do not deploy it to a public host, expose it through port forwarding, or use it to scan networks you do not own or have explicit permission to assess. Do not enter real passwords or sensitive information.

## Before any deployment

A security review must verify authentication and authorization, CSRF protection, input validation, safe output rendering, rate limiting, network-scan scope enforcement, secret management, logging redaction, dependency maintenance, and production server configuration. The scanner must not run automatically for unauthenticated requests.

## Current setup

The project currently uses Flask and imports additional local modules. Dependency and runtime instructions are incomplete; inspect the source and dependency manifest before attempting to run it. Do not treat a successful local start as evidence of security.

## Contributing

Security fixes should be narrowly scoped, tested, and documented. Do not add features that increase remote access or scanning capability before the security boundaries above are addressed.
