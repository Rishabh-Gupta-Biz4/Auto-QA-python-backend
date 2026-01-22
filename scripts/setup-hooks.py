import subprocess
import sys
import os

def setup_pre_commit_hooks():
    print("Setting up pre-commit hooks...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "pre-commit"], check=True)
        print("✓ pre-commit installed successfully")
    except subprocess.CalledProcessError:
        print("✗ Failed to install pre-commit")
        return False
    
    try:
        subprocess.run(["pre-commit", "install"], check=True)
        print("✓ Git hooks installed successfully")
    except subprocess.CalledProcessError:
        print("✗ Failed to install git hooks")
        return False
    
    try:
        subprocess.run(["pre-commit", "run", "--all-files"], check=False)
        print("✓ Pre-commit hooks executed on all files")
    except subprocess.CalledProcessError:
        print("⚠ Some hooks failed (this is normal on first run)")
    
    print("\n✓ Setup complete! Pre-commit hooks are now active.")
    print("  - Hooks will run automatically before each commit")
    print("  - To run manually: pre-commit run --all-files")
    return True

if __name__ == "__main__":
    if not os.path.exists(".git"):
        print("⚠ Warning: Not a git repository. Initialize git first with: git init")
        sys.exit(1)
    
    success = setup_pre_commit_hooks()
    sys.exit(0 if success else 1)
