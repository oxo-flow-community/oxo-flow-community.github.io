"""Resolve, verify, download, and extract the oxo-flow release binary."""
from __future__ import annotations

import hashlib
import pathlib
import re
import tarfile
import urllib.request

from scripts.fleet.github import USER_AGENT

ENGINE_REPO = "Traitome/oxo-flow"
TARGET = "x86_64-unknown-linux-gnu.tar.gz"
VERSION_HINT = re.compile(r"(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)")


class EngineError(RuntimeError):
    pass


def select_asset(release: dict, version: str | None = None) -> dict:
    target = (f"oxo-flow-v{version}-{TARGET}" if version
              else f"oxo-flow-latest-{TARGET}")
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        if "-web-" in name:
            continue
        if name == target:
            return asset
    raise EngineError(f"release has no asset {target}")


def resolve(gh, tag: str | None = None) -> dict:
    if tag:
        release = gh.release(ENGINE_REPO, tag)
        if not release:
            raise EngineError(f"no release for tag {tag}")
        version = tag.lstrip("v")
        asset = select_asset(release, version)
    else:
        release = gh.latest_release(ENGINE_REPO)
        if not release:
            raise EngineError("no latest release")
        version = str(release.get("tag_name", "")).lstrip("v")
        asset = select_asset(release, None)
    digest = str(asset.get("digest") or "").removeprefix("sha256:")
    return {
        "version": version,
        "asset": asset["name"],
        "url": asset["browser_download_url"],
        "sha256": digest or None,
    }


def download(url: str, dest: pathlib.Path, token: str | None = None,
             expected_sha256: str | None = None) -> pathlib.Path:
    dest = pathlib.Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    if expected_sha256:
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected_sha256:
            raise ValueError(f"engine digest mismatch: {actual} != {expected_sha256}")
    dest.write_bytes(data)
    return dest


def extract_engine(tar_path: pathlib.Path, dest: pathlib.Path) -> pathlib.Path:
    dest = pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path) as archive:
        archive.extractall(dest, filter="data")
    for candidate in [dest / "oxo-flow", *dest.rglob("oxo-flow")]:
        if candidate.is_file():
            candidate.chmod(candidate.stat().st_mode | 0o111)
            return candidate
    raise EngineError(f"no oxo-flow binary inside {tar_path}")


def parse_engine_version(output: str) -> str:
    match = VERSION_HINT.search(output)
    if not match:
        raise ValueError(f"cannot parse engine version from {output!r}")
    return match.group(1)
