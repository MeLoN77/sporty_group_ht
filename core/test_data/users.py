import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_USER_ID = os.environ.get("USER_ID", "test-user-roman")
UNAUTHORIZED_USER_ID = ""
INVALID_USER_ID = "   "
