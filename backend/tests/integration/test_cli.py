"""Tests for out-of-band support-agent account provisioning."""

import os
import subprocess
import sys

from app.core.config import Settings
from app.modules.auth.security import PasswordService
from tests.support import BACKEND_DIR, fetch_all


def test_cli_provisions_support_agent_without_printing_secrets(
    clean_database: str,
    test_settings: Settings,
    password_service: PasswordService,
) -> None:
    password = "ProvisionedAgent123!"
    environment = os.environ.copy()
    environment["DATABASE_URL"] = clean_database
    environment["JWT_SECRET_KEY"] = test_settings.jwt_secret_key.get_secret_value()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "app.cli",
            "create-user",
            "--email",
            "Agent@Example.com",
            "--display-name",
            "Provisioned Agent",
            "--role",
            "SUPPORT_AGENT",
            "--password-stdin",
        ],
        cwd=BACKEND_DIR,
        env=environment,
        input=f"{password}\n",
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert password not in result.stdout
    assert password not in result.stderr
    assert "argon2" not in result.stdout
    assert "argon2" not in result.stderr

    rows = fetch_all(
        clean_database,
        "SELECT email, display_name, role, is_active, password_hash FROM users",
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["email"] == "agent@example.com"
    assert row["display_name"] == "Provisioned Agent"
    assert row["role"] == "SUPPORT_AGENT"
    assert row["is_active"] is True
    assert row["password_hash"].startswith("$argon2id$")
    assert password_service.verify_password(password, row["password_hash"])
