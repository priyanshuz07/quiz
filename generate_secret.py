"""Create a unique key once for this QuizMaster installation."""

import os
import secrets
from pathlib import Path


if __name__ == "__main__":
    key_path = Path(__file__).resolve().with_name(".secret_key")
    try:
        key_file = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print("QuizMaster already has a secret key.")
    else:
        with os.fdopen(key_file, "w", encoding="utf-8") as file:
            file.write(secrets.token_urlsafe(48) + "\n")
        print("Created QuizMaster's secret key.")
