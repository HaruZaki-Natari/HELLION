#!/usr/bin/env python3
import argparse
import base64
import os
from pathlib import Path
import secrets
import subprocess


def main():
    parser = argparse.ArgumentParser(description="Create a private HELLION signing identity and set GitHub Secrets.")
    parser.add_argument("--repo", required=True)
    arguments = parser.parse_args()
    directory = Path.home() / ".local/share/hellion-signing"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory.chmod(0o700)
    keystore = directory / "hellion.p12"
    password_file = directory / "password"
    if keystore.exists() != password_file.exists():
        raise SystemExit("Incomplete signing identity. Restore its backup; do not silently replace the key.")
    if not keystore.exists():
        password_file.write_text(secrets.token_urlsafe(48))
        password_file.chmod(0o600)
        environment = dict(os.environ, HELLION_SETUP_PASSWORD=password_file.read_text())
        subprocess.run([
            "keytool", "-genkeypair", "-noprompt", "-keystore", str(keystore),
            "-storetype", "PKCS12", "-alias", "hellion", "-keyalg", "RSA",
            "-keysize", "3072", "-validity", "10000", "-dname", "CN=HELLION Early Access",
            "-storepass:env", "HELLION_SETUP_PASSWORD", "-keypass:env", "HELLION_SETUP_PASSWORD",
        ], env=environment, check=True)
        keystore.chmod(0o600)
    for name, value in (
        ("HELLION_KEYSTORE_B64", base64.b64encode(keystore.read_bytes())),
        ("HELLION_STORE_PASSWORD", password_file.read_bytes()),
    ):
        subprocess.run(["gh", "secret", "set", name, "--repo", arguments.repo], input=value, check=True)
    print("HELLION signing identity is private; repository Secrets configured. Back up the private signing directory.")


if __name__ == "__main__":
    main()
