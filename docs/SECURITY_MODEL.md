# TOOL-H security model

## Defaults

TOOL-H is a local terminal application. It does not start an HTTP server or automatically scan a network. Local interface inventory reads operating-system interface metadata only.

## Input handling

Hostname, URL, and password inputs are processed by separate service functions. Password input is evaluated in memory and is not accepted by the history or report APIs. Terminal output disables Rich markup parsing so untrusted response content is displayed as text.

## Network behavior

DNS resolution performs a resolver lookup. TLS and HTTP header inspection are read-only checks with connection timeouts. The web checker rejects non-public resolved addresses and does not follow redirects. Only assess domains and systems for which you have explicit authorization.

## Local data

Assessment summaries are stored in SQLite under the user data directory. Reports are JSON files with restrictive permissions where the platform supports them. Do not share reports containing private host information.

## Known limitations

The first TUI release does not include a full dependency vulnerability auditor, third-party reputation service, HTML report renderer, or comprehensive Termux runtime validation. DNS rebinding resistance for HTTP requests and deeper platform-specific permission handling require additional review before treating this tool as suitable for high-risk environments.
