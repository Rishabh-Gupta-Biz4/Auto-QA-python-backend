import subprocess
import sys

def run_formatters():
    print("Running code formatters...\n")
    
    print("1. Running isort (import sorting)...")
    try:
        subprocess.run(["isort", "app", "tests"], check=True)
        print("✓ isort completed\n")
    except subprocess.CalledProcessError:
        print("✗ isort failed\n")
    
    print("2. Running black (code formatting)...")
    try:
        subprocess.run(["black", "app", "tests"], check=True)
        print("✓ black completed\n")
    except subprocess.CalledProcessError:
        print("✗ black failed\n")
    
    print("3. Running flake8 (linting)...")
    try:
        subprocess.run(["flake8", "app", "tests"], check=True)
        print("✓ flake8 completed\n")
    except subprocess.CalledProcessError:
        print("⚠ flake8 found issues\n")
    
    print("✓ Formatting complete!")

if __name__ == "__main__":
    run_formatters()
