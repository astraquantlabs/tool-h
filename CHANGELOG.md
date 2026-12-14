# Changelog

## 2.1.0

### Added
- Local listening-service inventory without remote host probing.
- Optional Python dependency vulnerability audit through pip-audit.
- In-app execution of TOOL-H's local pytest suite.
- Masked password input in the terminal interface.

### Security
- Web-header checks connect to a validated public IP address, closing the DNS re-resolution gap.
- Web checks restrict targets to standard HTTP/HTTPS ports and reject mixed public/private DNS answers.
