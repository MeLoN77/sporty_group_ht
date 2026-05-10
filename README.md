# Sporty Group — QA Engineer Home Assignment

Automated test suite for the **Single Bet Placement** feature.
Built with Python 3, Selenium WebDriver, and `requests`.

---

## Project structure

```
sporty_group_ht/
├── core/
│   ├── api_clients/          # HTTP clients per API resource
│   │   ├── __init__.py
│   │   ├── matches_client.py
│   │   ├── balance_client.py
│   │   └── bet_client.py
│   ├── ui_module/            # Selenium Page Object Model
│   │   ├── __init__.py
│   │   ├── base_page.py
│   │   ├── match_list_page.py
│   │   └── bet_slip_page.py
│   ├── models/               # Pydantic response models
│   │   ├── __init__.py
│   │   ├── match.py
│   │   ├── balance.py
│   │   └── bet.py
│   ├── validators/           # Shared API response validators
│   │   ├── __init__.py
│   │   └── api_validators.py
│   ├── test_data/            # Static test input data
│   │   ├── __init__.py
│   │   ├── bet_payloads.py
│   │   └── users.py
│   ├── base_client.py        # Base HTTP client (parent for all API clients)
│   ├── utils.py              # Shared utility helpers
│   └── logger.py             # Colored console + file logger
├── tests/
│   ├── api/
│   │   ├── test_place_bet.py
│   │   ├── test_matches.py
│   │   └── test_balance.py
│   ├── ui/
│   │   └── test_bet_placement_e2e.py
│   └── conftest.py           # Shared Pytest fixtures
├── project_scripts/
│   ├── run_sca.py            # Cross-platform SCA runner (Windows + Unix)
│   ├── verify_branch_name.py # Pre-commit branch name validation hook
│   └── .pre-commit-config.yaml
├── docs/
│   ├── test_plan.md
│   ├── bug_reports.md
│   └── strategy_and_recommendations.md
├── logs/                     # Auto-created at runtime (gitignored)
├── pyproject.toml
├── pytest.ini
├── requirements.txt
├── .ruff.toml
├── .flake8
├── .gitignore
└── Jenkinsfile
```

---

## Requirements

- Python **3.11+**
- Google Chrome (latest stable)
- `chromedriver` matching your Chrome version — must be on `PATH`

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/MeLoN77/sporty_group_ht.git
cd sporty_group_ht
```

### 2. Create and activate a virtual environment

```bash
# Unix / macOS
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install pre-commit hooks

```bash
pre-commit install
pre-commit install --hook-type commit-msg
```

### 5. Configure environment variables

Create a `.env` file in the project root (never commit it):

```env
BASE_URL=https://qae-assignment-tau.vercel.app
USER_ID=your-user-id-here
LOGLEVEL=debug
```

Or export them directly:

```bash
export BASE_URL=https://qae-assignment-tau.vercel.app
export USER_ID=your-user-id-here
```

---

## Running tests

### All tests

```bash
pytest
```

### API tests only

```bash
pytest tests/api/ -v
```

### UI tests only

```bash
pytest tests/ui/ -v
```

### With log level override

```bash
LOGLEVEL=debug pytest -v
```

### Generate HTML report (requires pytest-html)

```bash
pytest --html=reports/report.html --self-contained-html
```

---

## Static Code Analysis (SCA)

Run all linters manually via the cross-platform script:

```bash
python project_scripts/run_sca.py
```

This runs `isort`, `flake8`, and `ruff` in sequence and exits with a non-zero
code if any stage fails — safe to use in CI.

### Pre-commit (runs automatically on `git commit`)

Stages in order:

1. **verify-branch-name** — enforces `feature/`, `bugfix/`, `hotfix/`, `chore/` prefixes
2. **isort** — import ordering
3. **flake8** — PEP 8 + complexity checks
4. **ruff** — fast linting + format check

Run manually against all files:

```bash
pre-commit run --all-files
```

## Running pre-commit manually

Run all `pre-commit` stage hooks against every file without committing:

```bash
pre-commit run --all-files
```

Run a specific hook only:

```bash
pre-commit run flake8 --all-files
pre-commit run ruff-lint --all-files
pre-commit run verify-branch-name --all-files
```

Validate your commit message before committing:

```bash
echo "[NOJIRA] your message here" | python project_scripts/verify_commit_message.py /dev/stdin
```

Or use the SCA runner directly (no git involved):

```bash
python project_scripts/run_sca.py
```

---
## Reporting

Run this command to generate report after test run:
```bash
allure generate reports/allure-results -o reports/allure-report --clean --single-file
```



---

## Tech stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | Language |
| Selenium WebDriver | UI automation |
| requests | API testing |
| Pytest | Test runner |
| Pydantic v2 | Response model validation |
| colorlog | Colored console logging |
| isort | Import sorting |
| flake8 | PEP 8 linting |
| ruff | Fast linting + formatting |
| pre-commit | Git hook manager |

---

## Branch naming convention

Branches must follow the pattern:

```
<type>/<short-description>
```

Valid types: `feature`, `bugfix`, `hotfix`, `chore`

Examples:
- `feature/add-api-tests`
- `bugfix/fix-bet-slip-selector`
- `chore/update-dependencies`

---

## Deliverables

| File | Description |
|---|---|
| `docs/test_plan.md` | 5–6 prioritized test scenarios |
| `docs/bug_reports.md` | Defects found during execution |
| `docs/strategy_and_recommendations.md` | Automation rationale + scale-up recommendations |

---

## Author

Roman Holovko — Senior SDET