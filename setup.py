from setuptools import setup, find_packages

setup(
    name="auto-qa-python-backend",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.109.0",
        "uvicorn[standard]==0.27.0",
        "sqlalchemy==2.0.25",
        "pymysql==1.1.0",
        "cryptography==42.0.0",
        "pydantic==2.5.3",
        "pydantic-settings==2.1.0",
        "python-jose[cryptography]==3.3.0",
        "passlib[bcrypt]==1.7.4",
        "python-multipart==0.0.6",
        "python-socketio==5.11.1",
        "aiofiles==23.2.1",
        "email-validator==2.1.0",
    ],
    extras_require={
        "dev": [
            "pytest==7.4.4",
            "pytest-asyncio==0.23.3",
            "pytest-cov==4.1.0",
            "httpx==0.26.0",
            "black==24.1.1",
            "flake8==7.0.0",
            "mypy==1.8.0",
            "pyright==1.1.350",
            "isort==5.13.2",
            "pre-commit==3.6.0",
        ]
    },
    python_requires=">=3.9",
)
