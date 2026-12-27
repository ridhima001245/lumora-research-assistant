import subprocess
import sys
from pathlib import Path

# Run tests/test_api.py using the current python executable
current_dir = Path(__file__).resolve().parent
test_file = current_dir / "tests" / "test_api.py"

if not test_file.exists():
    test_file = current_dir / "backend" / "tests" / "test_api.py"

exit_code = subprocess.call([sys.executable, str(test_file)])
sys.exit(exit_code)
