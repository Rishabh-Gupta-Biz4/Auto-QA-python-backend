AUTO QA PYTHON BACKEND - FastAPI
================================

SETUP INSTRUCTIONS
------------------

1. Install Python 3.9 or higher

2. Create virtual environment:
   python -m venv venv

3. Activate virtual environment:
   Windows: venv\Scripts\activate
   Linux/Mac: source venv/bin/activate

4. Install dependencies:
   pip install -r requirements.txt

5. Setup pre-commit hooks (Python's equivalent to Husky):
   python scripts/setup-hooks.py
   OR
   npm run setup

6. Copy .env.example to .env and update database credentials:
   cp .env.example .env

7. Make sure MySQL is running and database exists:
   - DB_HOST=localhost
   - DB_PORT=3306
   - DB_USER=root
   - DB_PASSWORD=root
   - DB_NAME=auto_qa_db

8. Run the application:
   python run.py
   OR
   npm run dev
   
   OR with uvicorn directly:
   uvicorn app.main:app --reload --port 8000

9. API Documentation will be available at:
   http://localhost:8000/api-docs


RUNNING TESTS (Pytest Setup)
-----------------------------

Run all tests:
pytest
OR
npm test

Run with coverage:
pytest --cov=app --cov-report=html
OR
npm run test:cov

Run specific test file:
pytest tests/test_auth.py

Run specific marker:
pytest -m unit


CODE FORMATTING & LINTING (Prettier/Black Equivalent)
------------------------------------------------------

Format code (Black is Python's Prettier):
black app tests
OR
npm run format

Check formatting:
black --check app tests
OR
npm run format:check

Sort imports:
isort app tests

Run linting:
flake8 app tests
OR
npm run lint

Type checking with Pyright:
pyright
OR
npm run pyright

Type checking with MyPy:
mypy app
OR
npm run mypy

Run all type checkers:
python scripts/type-check.py
OR
npm run type-check

Run all formatters:
python scripts/format.py


PRE-COMMIT HOOKS (Husky Equivalent)
------------------------------------

Install hooks:
pre-commit install
OR
npm run hooks:install

Run hooks manually:
pre-commit run --all-files
OR
npm run hooks:run

Hooks will automatically run on:
- trailing whitespace
- end-of-file fixer
- yaml/json/toml validation
- black formatting
- flake8 linting
- isort import sorting
- pyright type checking
- mypy type checking


PROJECT STRUCTURE
-----------------

app/
├── core/
│   ├── auth/              # JWT authentication & dependencies
│   ├── config/            # Pydantic settings
│   ├── schemas/           # Shared base schemas
│   ├── services/          # Background tasks & file services
│   ├── utils/             # Decorators, generators, helpers, logger
│   └── database.py        # Database configuration
├── features/              # Feature-based routing
│   ├── auth/              # Authentication routes
│   ├── test_cases/        # Test case management
│   ├── dashboard/         # Dashboard statistics
│   ├── notifications/     # Notifications
│   └── subscription/      # Subscription management
├── models/                # SQLAlchemy ORM models
└── main.py                # FastAPI application entry point


KEY FEATURES IMPLEMENTED
-------------------------

1. Decorator for logging execution time
   - Location: app/core/utils/decorators.py
   - Usage: @log_execution_time decorator on functions

2. Generator for reading large files line by line
   - Location: app/core/utils/generators.py
   - Functions: read_large_file_sync, read_large_file_async, read_file_chunks

3. Background async functionality
   - Location: app/core/services/background_tasks.py
   - Usage: BackgroundTasks in FastAPI routes

4. CRUD operations with Generic and Extended types
   - Base Repository: app/features/auth/repository.py (BaseRepository[T])
   - Extended: AuthRepository, TestCaseRepository, TestExecutionRepository

5. Pytest setup
   - Configuration: pytest.ini, pyproject.toml
   - Tests: tests/ directory

6. Pyright setup (Type Checking)
   - Configuration: pyrightconfig.json
   - Scripts: scripts/type-check.py
   - Pre-commit hooks enabled

7. Generic Type (BaseRepository[T]) and Extended Types
   - Generic: BaseRepository uses TypeVar T
   - Extended: Specific repositories extend BaseRepository


API ENDPOINTS
-------------

Authentication:
POST   /api/v1/auth/register              - Register new user
POST   /api/v1/auth/verify-otp-register   - Verify OTP and complete registration
POST   /api/v1/auth/login                 - User login
GET    /api/v1/auth/profile               - Get user profile (requires auth)
PUT    /api/v1/auth/profile               - Update user profile (requires auth)
POST   /api/v1/auth/logout                - User logout (requires auth)

Test Cases:
POST   /api/v1/test-cases/                - Create test case
GET    /api/v1/test-cases/                - Get all test cases
GET    /api/v1/test-cases/{id}            - Get test case by ID
PUT    /api/v1/test-cases/{id}            - Update test case
DELETE /api/v1/test-cases/{id}            - Delete test case
POST   /api/v1/test-cases/{id}/execute    - Execute test case (background)
GET    /api/v1/test-cases/{id}/executions - Get executions

Dashboard:
GET    /api/v1/dashboard/stats            - Get dashboard statistics
GET    /api/v1/dashboard/recent-activity  - Get recent activity

Notifications:
GET    /api/v1/notifications/             - Get notifications
POST   /api/v1/notifications/{id}/mark-read - Mark as read

Subscription:
GET    /api/v1/subscription/status        - Get subscription status
POST   /api/v1/subscription/create        - Create subscription


DATABASE MODELS
---------------

All models are located in app/models/:
- User (users)
- Project (projects)
- TestFlow (test_flows)
- TestCase (test_cases)
- TestExecution (test_executions)
- BugReport (bug_reports)
- TestReport (test_reports)
- AuditLog (audit_logs)

Models are compatible with existing MySQL database from Node.js backend.


DEVELOPMENT WORKFLOW
--------------------

Using NPM scripts (similar to Node.js workflow):
npm run setup        - Setup pre-commit hooks
npm run format       - Format code with black and isort
npm run lint         - Run flake8 linting
npm run type-check   - Run Pyright and MyPy type checking
npm run pyright      - Run Pyright only
npm run mypy         - Run MyPy only
npm test             - Run pytest
npm run test:cov     - Run tests with coverage
npm run dev          - Start development server
npm run clean        - Clean up cache files

Using Make commands:
make install         - Install production dependencies
make dev-install     - Install development dependencies
make setup           - Setup pre-commit hooks
make format          - Format code
make lint            - Run linting
make type-check      - Run Pyright and MyPy
make test            - Run tests
make test-cov        - Run tests with coverage
make run             - Start server
make clean           - Clean up files

Using Python directly:
python scripts/setup-hooks.py  - Setup hooks
python scripts/format.py        - Format code
python scripts/type-check.py    - Run type checkers
python scripts/test.py          - Run tests
python run.py                   - Start server


NOTES
-----

- Uses same database as Node.js backend (auto_qa_db)
- JWT tokens compatible with existing frontend
- All environment variables from .env file
- Background tasks support for async operations
- Comprehensive logging with rotation
- Rate limiting ready (can be added via middleware)
- CORS configured for frontend integration
