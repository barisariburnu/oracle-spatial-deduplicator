# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Unit tests for core functionality
- Docker support for easy deployment
- CI/CD pipeline integration
- Support for additional spatial comparison operations (e.g., SDO_WITHIN_DISTANCE)
- Configuration validation before processing
- Dry-run mode for testing before actual processing

## [1.0.0] - 2025-11-26

### Added
- ✨ Initial open-source release
- 🎯 Configuration-based architecture using environment variables
- 📝 Comprehensive documentation (README, CONTRIBUTING, CHANGELOG)
- 🔧 Environment variable configuration via `.env` files
- 🏗️ Modular code structure with `config.py` separation
- 🔍 Automated duplicate geometry detection using `SDO_EQUAL`
- 📊 Smart record prioritization based on field completeness
- 📦 Batch processing for handling large datasets
- 🪵 Structured logging with JSON detail support
- 🔄 Automated cleanup of processed records
- 🛡️ Comprehensive error handling and reporting
- 📚 Detailed API documentation in docstrings
- 🌍 Support for custom table names via configuration
- ⚙️ Configurable batch sizes and processing parameters

### Changed
- 🔄 Refactored from hardcoded configuration to environment-based
- 📝 Improved logging format with structured details
- 🏗️ Reorganized code into cleaner, more maintainable structure
- 📖 Enhanced README with detailed examples and troubleshooting

### Fixed
- 🐛 Database connection error handling
- 🔧 Spatial index verification logic
- 📝 Logging file path configuration

### Security
- 🔒 Removed hardcoded credentials from source code
- 🔐 Added `.env.example` for secure configuration
- 📋 Added security best practices to documentation
- ⚠️ Added warning about not committing `.env` files

## [0.1.0] - 2025-11-15 (Pre-release)

### Added
- Initial prototype implementation
- Basic geometry comparison functionality
- Simple logging system
- Hardcoded configuration

### Notes
- This version was for internal use only
- Not suitable for production or open-source distribution

---

## Version History Summary

- **1.0.0** (2025-11-26): First public release with full documentation and configuration support
- **0.1.0** (2025-11-15): Internal prototype

---

## How to Update This Changelog

When contributing, please add your changes under the `[Unreleased]` section in the appropriate category:

- **Added** for new features
- **Changed** for changes in existing functionality
- **Deprecated** for soon-to-be removed features
- **Removed** for now removed features
- **Fixed** for any bug fixes
- **Security** for vulnerability fixes

Use emojis to make entries more scannable:
- ✨ New features
- 🐛 Bug fixes
- 📝 Documentation
- 🔧 Configuration
- 🔒 Security
- ⚡ Performance
- 🏗️ Code structure
- 🔄 Refactoring
- 📦 Dependencies
- 🚀 Deployment

Example:
```markdown
## [Unreleased]

### Added
- ✨ Support for PostgreSQL/PostGIS databases
- 📝 Added FAQ section to documentation

### Fixed
- 🐛 Fixed memory leak in batch processing
```

---

For more details about each release, see the [GitHub Releases](https://github.com/barisariburnu/oracle-spatial-deduplicator/releases) page.
