# Tool-H — Experimental Flask Utility

An experimental Flask application that combines system information, a basic network-discovery module, reporting, and optional AI-related functionality.

<aside>
**Security status: NOT FOR PUBLIC DEPLOYMENT.** The current source is an early prototype. Do not expose it to the internet or an untrusted network.
</aside>

## Current implementation

The repository contains a Flask entry point and separate modules for scanning, system information, reporting, logging, and optional AI-related functionality. The scanner currently contains a hard-coded private-network target. The application binds to all network interfaces in its current entry point.

## Known security gaps

Before this project can be considered safe to deploy, it needs a security redesign and verification:

- Authentication and authorization are not established by the current visible entry point.
- Binding to `0.0.0.0` exposes the service on reachable interfaces; use loopback-only binding during local development.
- Network targets must be explicitly supplied, validated, and restricted to authorized ranges.
- Add CSRF protection for browser-based state-changing requests.
- Add request-size limits, rate limits, secure session configuration, and input validation.
- Do not expose scanner output, system details, or generated reports to unauthenticated users.
- Review AI-provider data handling and never send secrets or private network data without an explicit, documented reason.

## Safe development posture

Keep the application on a trusted local machine while it is being reviewed. Do not scan networks you do not own or have explicit permission to assess. Do not run the application with elevated privileges.

## Roadmap

1. Define the intended user and threat model.
2. Add automated tests for access control and input validation.
3. Replace implicit network targets with explicit, authorized scope.
4. Add authentication, CSRF defenses, rate limiting, and secure configuration.
5. Review data retention, report access, and third-party API data flows.
6. Add deployment documentation only after security tests pass.

## Contributing

Security reports should not include live targets, credentials, private IP inventories, or sensitive reports. Propose changes with tests and a clear description of their security impact.

## License

See the repository's `LICENSE` file, if present.
