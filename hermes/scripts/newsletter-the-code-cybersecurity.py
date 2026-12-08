"""Pre-run script for the The Code Cybersecurity digest cron job (see newsletters.py)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import newsletters  # noqa: E402

newsletters.run("The Code Cybersecurity", "beehiiv", "https://thecode-cybersecurity.beehiiv.com")
