"""
Run all tests
"""
import sys
import subprocess
from pathlib import Path


def run_test_file(test_file):
    """Run a single test file"""
    print(f"\n{'='*60}")
    print(f"Running {test_file.name}")
    print('='*60)
    
    result = subprocess.run(
        [sys.executable, str(test_file)],
        capture_output=False
    )
    
    return result.returncode == 0


def main():
    """Run all tests"""
    tests_dir = Path(__file__).parent / "tests"
    
    test_files = [
        tests_dir / "test_bot.py",
        tests_dir / "test_memory.py",
        tests_dir / "test_watchdog.py",
        tests_dir / "test_integration.py",
    ]
    
    print("="*60)
    print("RUNNING ALL TESTS")
    print("="*60)
    
    results = {}
    
    for test_file in test_files:
        if test_file.exists():
            success = run_test_file(test_file)
            results[test_file.name] = success
        else:
            print(f"\n⚠️  Test file not found: {test_file}")
            results[test_file.name] = False
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    all_passed = True
    for test_name, success in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_name}: {status}")
        if not success:
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("\n🎉 ALL TESTS PASSED!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
