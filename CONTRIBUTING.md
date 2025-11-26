# Contributing to Oracle Spatial Geometry Deduplicator

First off, thank you for considering contributing to this project! It's people like you that make this tool better for everyone.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
  - [Reporting Bugs](#reporting-bugs)
  - [Suggesting Enhancements](#suggesting-enhancements)
  - [Code Contributions](#code-contributions)
- [Development Setup](#development-setup)
- [Style Guidelines](#style-guidelines)
  - [Git Commit Messages](#git-commit-messages)
  - [Python Style Guide](#python-style-guide)
  - [Documentation Style](#documentation-style)
- [Pull Request Process](#pull-request-process)

## Code of Conduct

This project and everyone participating in it is governed by our commitment to providing a welcoming and respectful environment for all contributors. By participating, you are expected to uphold this standard.

### Our Standards

- Be respectful and inclusive
- Welcome newcomers and encourage diverse perspectives
- Be collaborative and constructive
- Focus on what is best for the community
- Show empathy towards other community members

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the [existing issues](https://github.com/barisariburnu/oracle-spatial-deduplicator/issues) to avoid duplicates.

When creating a bug report, please include:

- **Clear title** and description
- **Steps to reproduce** the problem
- **Expected behavior** vs actual behavior
- **Environment details**:
  - Python version
  - Oracle version
  - Operating system
  - Oracle Instant Client version
- **Log output** (if applicable)
- **Screenshots** (if applicable)

**Bug Report Template:**

```markdown
## Bug Description
[Clear description of the bug]

## Steps to Reproduce
1. [First step]
2. [Second step]
3. [Additional steps...]

## Expected Behavior
[What you expected to happen]

## Actual Behavior
[What actually happened]

## Environment
- Python version: [e.g., 3.10.5]
- Oracle version: [e.g., 19c]
- OS: [e.g., Windows 11, Ubuntu 22.04]
- Oracle Client: [e.g., 23.5]

## Logs
```
[Paste relevant log output]
```

## Additional Context
[Any other relevant information]
```

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

- **Clear title** and detailed description
- **Use case**: Explain why this enhancement would be useful
- **Proposed solution**: How you envision it working
- **Alternatives considered**: Any alternative solutions
- **Additional context**: Screenshots, examples, etc.

**Enhancement Template:**

```markdown
## Enhancement Description
[Clear description of the enhancement]

## Use Case
[Why this would be useful]

## Proposed Solution
[How it should work]

## Alternatives Considered
[Other approaches you've thought about]

## Additional Context
[Any other relevant information]
```

### Code Contributions

We welcome code contributions! Here are areas where you can help:

- **Bug fixes**: Fix reported issues
- **Feature implementations**: Add new features from the roadmap
- **Performance improvements**: Optimize existing code
- **Documentation**: Improve or translate documentation
- **Tests**: Add or improve test coverage
- **Examples**: Add usage examples

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/oracle-spatial-deduplicator.git
cd oracle-spatial-deduplicator
```

### 2. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

### 3. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt  # If exists
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your test database credentials
```

### 5. Make Your Changes

- Write clean, readable code
- Follow the style guidelines
- Add comments for complex logic
- Update documentation as needed

### 6. Test Your Changes

```bash
# Test manually with your development database
python app.py

# Run any automated tests
# pytest  # If tests exist
```

## Style Guidelines

### Git Commit Messages

- Use present tense ("Add feature" not "Added feature")
- Use imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit first line to 72 characters
- Reference issues and pull requests when relevant
- Use conventional commits format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(processor): add support for custom priority fields

fix(config): handle missing environment variables gracefully

docs(readme): add troubleshooting section

refactor(logging): improve structured logging format
```

### Python Style Guide

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) with some additions:

#### General Rules

- **Line length**: Maximum 100 characters (soft limit), 120 (hard limit)
- **Indentation**: 4 spaces (no tabs)
- **Encoding**: UTF-8
- **Imports**: Organize imports using this order:
  1. Standard library imports
  2. Related third-party imports
  3. Local application imports

#### Example

```python
# Standard library
import os
import logging
from typing import Dict, List

# Third-party
import oracledb
from dotenv import load_dotenv

# Local
from config import Config


class MyClass:
    """
    Class docstring following Google style.
    
    Attributes:
        attribute1: Description of attribute1
        attribute2: Description of attribute2
    """
    
    def my_method(self, param1: str, param2: int) -> bool:
        """
        Method docstring.
        
        Args:
            param1: Description of param1
            param2: Description of param2
            
        Returns:
            Description of return value
            
        Raises:
            ValueError: When param1 is invalid
        """
        pass
```

#### Naming Conventions

- **Classes**: `CapitalizedWords` (PascalCase)
- **Functions/Methods**: `lowercase_with_underscores` (snake_case)
- **Constants**: `UPPERCASE_WITH_UNDERSCORES`
- **Private methods**: `_leading_underscore`
- **Module names**: Short, lowercase names

#### Type Hints

Use type hints for function parameters and return values:

```python
def process_records(records: List[Dict], connection: oracledb.Connection) -> None:
    pass
```

#### Docstrings

- Use triple double quotes `"""`
- Follow Google style for docstrings
- Include description, args, returns, and raises sections

### Documentation Style

- Use **Markdown** for all documentation
- Use **clear headings** for organization
- Include **code examples** where appropriate
- Keep lines **under 100 characters** when possible
- Use **bold** for emphasis, `code` for technical terms
- Include **links** to related resources

## Pull Request Process

### Before Submitting

1. **Test your changes** thoroughly
2. **Update documentation** as needed
3. **Check code style** follows guidelines
4. **Write clear commit messages**
5. **Rebase on latest main** to avoid conflicts

### Submitting

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request** on GitHub with:
   - Clear title and description
   - Reference to related issues
   - Description of changes made
   - Testing performed
   - Screenshots (if applicable)

**Pull Request Template:**

```markdown
## Description
[Clear description of what this PR does]

## Related Issues
Fixes #[issue number]
Related to #[issue number]

## Changes Made
- [Change 1]
- [Change 2]
- [Change 3]

## Testing Performed
- [Test 1]
- [Test 2]

## Screenshots (if applicable)
[Add screenshots]

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] All tests passing
- [ ] Commit messages are clear
```

### Review Process

1. **Automatic checks** will run (if configured)
2. **Maintainer review**: Code will be reviewed by maintainers
3. **Address feedback**: Make requested changes
4. **Approval**: Once approved, PR will be merged
5. **Cleanup**: Delete your feature branch

### After Merge

- Your contribution will be credited
- Changes will appear in the next release
- You'll be added to contributors list

## Questions?

If you have questions:

- 📧 **Email**: barisariburnu@gmail.com
- 💬 **Discussions**: [GitHub Discussions](https://github.com/barisariburnu/oracle-spatial-deduplicator/discussions)
- 🐛 **Issues**: For bug reports and feature requests

## Thank You!

Your contributions make this project better for everyone. Whether you're fixing bugs, adding features, improving documentation, or helping others, your time and effort are greatly appreciated! 🙏

---

**Happy Contributing!** 🚀
