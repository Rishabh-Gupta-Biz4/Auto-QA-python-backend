import subprocess
import sys
import argparse

def run_tests(coverage=True, verbose=True, markers=None):
    print("Running pytest...\n")
    
    cmd = ["pytest"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend(["--cov=app", "--cov-report=term-missing", "--cov-report=html"])
    
    if markers:
        cmd.extend(["-m", markers])
    
    try:
        subprocess.run(cmd, check=True)
        print("\n✓ All tests passed!")
        return True
    except subprocess.CalledProcessError:
        print("\n✗ Some tests failed!")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run pytest with various options")
    parser.add_argument("--no-cov", action="store_true", help="Skip coverage reporting")
    parser.add_argument("--quiet", action="store_true", help="Run in quiet mode")
    parser.add_argument("-m", "--marker", help="Run tests with specific marker")
    
    args = parser.parse_args()
    
    success = run_tests(
        coverage=not args.no_cov,
        verbose=not args.quiet,
        markers=args.marker
    )
    
    sys.exit(0 if success else 1)
