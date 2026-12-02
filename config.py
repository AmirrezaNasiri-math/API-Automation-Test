import os
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "test_data"

BASE_URL = os.getenv("COM_BASE_URL", "http://127.0.0.1:8083").rstrip("/")
AUTH_BASE_URL = os.getenv("COM_AUTH_BASE_URL", "http://127.0.0.1:8084").rstrip("/")
TIMEOUT_BASE_URL = os.getenv("COM_TIMEOUT_BASE_URL", "http://127.0.0.1:8085").rstrip("/")
FU_PATH = "/com/api/v3/final-update"

# These are local test credentials from the supplied simulator, not production secrets.
AUTHORIZATION = os.getenv("COM_AUTHORIZATION", "Bearer lab-secret")
OM_MID = os.getenv("COM_MID", "OM-LAB-MID")

CONNECT_TIMEOUT = 2
READ_TIMEOUT = 5
DEFAULT_TIMEOUT = (CONNECT_TIMEOUT, READ_TIMEOUT)
SERVER_HANG_SECONDS = 3

PLAN_ID = "TP-S0-COM-002"
PLAN_VERSION = "2.1"
