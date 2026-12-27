# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-27

### Added
- Initial public release
- Tunisian Arabic ASR error diagnosis pipeline
- WER and CER computation (raw and corrected for accepted spellings)
- Two LLM agents for error classification and severity
- Human review interface (approve/reject errors)
- Third LLM agent for summary of approved figures
- Power BI export (fact and dimension tables)
- Bilingual documentation (English / French)
- 24 reference cases evaluated (21/24 passed with prompt v2)
- GitHub Actions CI (pytest)
- LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY

### Changed
- N/A

### Deprecated
- N/A

### Removed
- N/A

### Fixed
- N/A

### Security
- Secrets kept in `.env` (gitignored)
- No real audio processed (text-only demo data)