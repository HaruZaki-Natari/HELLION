#!/usr/bin/env python3
"""Build the mobile WCP catalog from publisher feeds and GitHub asset digests."""
import argparse
import collections
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
from urllib.parse import urlparse
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ("Arihany/WinlatorWCPHub", "pack.json", "wcphub"),
    ("Arihany/WinlatorWCPHub", "pack-caskade.json", "wcphub-caskade"),
    ("The412Banner/winlator-contents", "contents.json", "banner"),
)
REPOSITORIES = ("Arihany/WinlatorWCPHub", "The412Banner/Nightlies", "The412Banner/winlator-contents")
TYPES = {"DXVK", "VKD3D", "Box64", "WOWBox64", "FEXCore", "Wine", "Proton", "D7VK"}


def read_feed(repo, filename, cache, key):
    if cache:
        return json.loads((cache / (key + ".json")).read_text())
    with urlopen(f"https://raw.githubusercontent.com/{repo}/main/{filename}", timeout=30) as response:
        return json.load(response)


def release_assets(repo, cache, key):
    if cache:
        pages = json.loads((cache / (key + "-releases.json")).read_text())
    else:
        pages = json.loads(subprocess.check_output([
            "gh", "api", "--paginate", f"repos/{repo}/releases?per_page=100", "--slurp"
        ], text=True))
    for page in pages:
        for release in page:
            if not release.get("draft"):
                for asset in release["assets"]:
                    if asset.get("state") == "uploaded":
                        yield asset, release


def build_catalog(feeds, assets):
    result = {}
    for publisher, entries in feeds:
        for entry in entries:
            kind = entry.get("type")
            version = entry.get("verName", "")
            address = entry.get("remoteUrl", "")
            if kind not in TYPES or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+() -]{0,159}", version):
                continue
            if ".." in version or not address.lower().endswith((".wcp", ".wcp.xz", ".wcp.zst")):
                continue
            record = assets.get(address)
            if not record:
                continue
            asset, release = record
            digest = asset.get("digest") or ""
            if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest) or not 0 < asset["size"] <= 2 * 1024**3:
                continue
            path = urlparse(address)
            repo = "/".join(path.path.split("/")[1:3])
            if path.scheme != "https" or path.netloc != "github.com" or repo not in REPOSITORIES:
                continue
            code = int(entry["verCode"])
            if not 0 <= code <= 2**31 - 1:
                continue
            lower = address.lower()
            architecture = "ARM64EC / FEX" if "arm64ec" in lower else "x86_64 / WoW64"
            if kind in ("Box64", "FEXCore"):
                architecture = "Android ARM64 host"
            notes = "Community WCP. Device compatibility is not benchmarked."
            if "arm64ec" in lower:
                notes += " Requires a matching ARM64EC runtime and FEX configuration."
            if kind in ("Wine", "Proton"):
                notes += " Runtime/prefix compatibility must be checked before switching."
            result.setdefault((kind, version, code), dict(
                type=kind, verName=version, verCode=code, remoteUrl=address,
                sha256=digest[7:], downloadSize=asset["size"], publisher=repo,
                architecture=architecture, notes=notes, source=release["html_url"],
                publishedAt=asset["updated_at"],
            ))
    return sorted(result.values(), key=lambda entry: (entry["type"], entry["verName"], entry["verCode"]))


def inspect_archive(entry, cache):
    cache.mkdir(parents=True, exist_ok=True)
    metadata = cache / (entry["sha256"] + ".json")
    if metadata.is_file():
        profile = json.loads(metadata.read_text())
    else:
        with tempfile.TemporaryDirectory(prefix="hellion-wcp-", dir=os.environ.get("TMPDIR")) as directory:
            archive = Path(directory) / "package.wcp"
            digest = hashlib.sha256()
            total = 0
            with urlopen(entry["remoteUrl"], timeout=90) as response, archive.open("wb") as output:
                while chunk := response.read(256 * 1024):
                    total += len(chunk)
                    if total > entry["downloadSize"]:
                        raise ValueError("Archive exceeded its pinned size")
                    digest.update(chunk)
                    output.write(chunk)
            if total != entry["downloadSize"] or digest.hexdigest() != entry["sha256"]:
                raise ValueError("Publisher asset size or SHA-256 changed")
            try:
                with tarfile.open(archive) as package:
                    manifest = next(member for member in package if member.name in ("profile.json", "./profile.json"))
                    if not manifest.isfile() or manifest.size > 128 * 1024:
                        raise ValueError("Invalid WCP profile")
                    profile = json.load(package.extractfile(manifest))
            except tarfile.ReadError:
                profile = json.loads(subprocess.check_output([
                    "tar", "--zstd", "-xOf", str(archive), "profile.json"
                ], timeout=90))
            metadata.write_text(json.dumps(profile, indent=2) + "\n")
    if profile.get("type", "").lower() != entry["type"].lower():
        raise ValueError("Unexpected package type")
    name = profile.get("versionName", "")
    code = int(profile.get("versionCode", -1))
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+() -]{0,159}", name) or ".." in name or not 0 <= code <= 2**31 - 1:
        raise ValueError("Invalid WCP identity")
    description = profile.get("description", "")
    if "gamehub" in description.lower() or re.search(r"(?:^|[-_])GH(?:$|[-_])", entry["verName"], re.I):
        raise ValueError("Omitted repack with unclear proprietary provenance")
    return dict(entry, verName=name, verCode=code, catalogLabel=entry["verName"], archiveProfileVerified=True)


def audit_catalog(catalog, cache, workers=4):
    verified = {}
    def inspect(entry):
        try:
            return inspect_archive(entry, cache)
        except Exception as error:
            print("Omitted:", entry["type"], entry["verName"], str(error), flush=True)
            return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for index, result in enumerate(pool.map(inspect, catalog), 1):
            if result:
                verified.setdefault((result["type"], result["verName"], result["verCode"]), result)
            print(f"Inspected {index}/{len(catalog)}; {len(verified)} distinct WCP identities", flush=True)
    return sorted(verified.values(), key=lambda entry: (entry["type"], entry["verName"], entry["verCode"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Use downloaded publisher feeds and paginated release JSON")
    parser.add_argument("--audit-packages", type=Path, required=True, help="Verify every asset and cache its embedded WCP profile by SHA-256")
    parser.add_argument("--workers", type=int, default=4)
    options = parser.parse_args()
    keys = ("wcphub", "banner", "banner-contents")
    assets = {asset["browser_download_url"]: (asset, release)
              for repo, key in zip(REPOSITORIES, keys)
              for asset, release in release_assets(repo, options.cache, key)}
    feeds = [(repo, read_feed(repo, filename, options.cache, key)) for repo, filename, key in SOURCES]
    catalog = build_catalog(feeds, assets)
    catalog = audit_catalog(catalog, options.audit_packages, max(1, min(options.workers, 8)))
    if not catalog:
        raise SystemExit("No verified publisher assets; existing catalog was not changed")
    destination = ROOT / "app/src/main/assets/hellion/components.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(catalog, indent=2) + "\n")
    print(len(catalog), dict(collections.Counter(entry["type"] for entry in catalog)))


if __name__ == "__main__":
    main()
