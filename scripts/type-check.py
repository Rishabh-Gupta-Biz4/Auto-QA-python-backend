import subprocess
import sys

def run_type_checkers():
    print("Running type checkers...\n")
    
    print("1. Running Pyright (Primary Type Checker)...")
    try:
        result = subprocess.run(["pyright"], capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        if result.returncode == 0:
            print("✓ Pyright completed successfully\n")
        else:
            print("⚠ Pyright found issues\n")
    except FileNotFoundError:
        print("✗ Pyright not found. Install with: pip install pyright\n")
    except subprocess.CalledProcessError:
        print("⚠ Pyright found issues\n")
    
    print("2. Running MyPy (Secondary Type Checker)...")
    try:
        subprocess.run(["mypy", "app"], check=False)
        print("✓ MyPy completed\n")
    except FileNotFoundError:
        print("⚠ MyPy not found\n")
    except subprocess.CalledProcessError:
        print("⚠ MyPy found issues\n")
    
    print("Type checking complete!")

if __name__ == "__main__":
    run_type_checkers()
