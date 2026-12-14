# Tool-H — Experimental Flask Utility

An experimental Flask application that combines a local system-information view, a network-discovery helper, and other small utilities.

> **Security warning — do not deploy this application to a public server.** The current code starts Flask on `0.0.0.0`, has no demonstrated authentication or CSRF protection, and triggers network discovery while serving the home page. Treat it as an untrusted local prototype. Do not expose it to the internet or an untrusted LAN.

## Current implementation

The repository contains:

- A Flask application and HTML templates.
- A network-discovery helper using a configured private address range.
- System-information and report helpers.
- A password-checking helper.
- An AI integration module.

The current implementation is incomplete. The presence of a feature module does not mean the feature is secure, production-ready, or fully tested.

## Before any deployment

A security review and remediation are required before this project is run outside an isolated development environment. At minimum:

- Bind to loopback by default and do not expose the development server.
- Add authentication and authorization before exposing any interface.
- Add CSRF protection, input validation, request limits, and safe error handling.
- Make network discovery explicit and restricted to networks the operator owns or is authorized to assess.
- Remove secrets from source and load them from environment variables.
- Add tests for access control, input handling, and error paths.
- Use a production WSGI server only after the application has been reviewed and hardened.

## Development status

Experimental / not production-ready. Issues and pull requests should focus on security, documentation, and test coverage before feature expansion.

## Responsible use

Only assess devices and networks for which you have explicit authorization. Do not publish private IP inventories, credentials, or system reports.

## License

See the repository's LICENSE, if present.
