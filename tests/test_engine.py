from __future__ import annotations

import hashlib
import tarfile

import pytest

from scripts.fleet.engine import (
    download,
    extract_engine,
    parse_engine_version,
    select_asset,
)


def test_select_asset_rejects_web_and_picks_exact():
    release = {"tag_name": "v0.31.0", "assets": [
        {"name": "oxo-flow-web-v0.31.0-x86_64-unknown-linux-gnu.tar.gz"},
        {"name": "oxo-flow-latest-x86_64-unknown-linux-gnu.tar.gz"},
        {"name": "oxo-flow-v0.31.0-x86_64-unknown-linux-gnu.tar.gz"}]}
    asset = select_asset(release, "0.31.0")
    assert asset["name"] == "oxo-flow-v0.31.0-x86_64-unknown-linux-gnu.tar.gz"


def test_select_asset_latest():
    release = {"tag_name": "v0.31.0", "assets": [
        {"name": "oxo-flow-latest-x86_64-unknown-linux-gnu.tar.gz"}]}
    assert select_asset(release, None)["name"].startswith("oxo-flow-latest-")


def test_parse_engine_version():
    assert parse_engine_version("oxo-flow 0.31.0\n") == "0.31.0"
    assert parse_engine_version("oxo-flow 0.21.1 (abc123)") == "0.21.1"


def test_extract_engine(tmp_path):
    binary = tmp_path / "oxo-flow"
    binary.write_text("#!/bin/sh\necho 'oxo-flow 0.31.0'\n")
    binary.chmod(0o755)
    tar = tmp_path / "engine.tar.gz"
    with tarfile.open(tar, "w:gz") as tf:
        tf.add(binary, arcname="oxo-flow")
    out = extract_engine(tar, tmp_path / "out")
    assert out.name == "oxo-flow"
    assert out.stat().st_mode & 0o111


def test_download_verifies_digest(tmp_path):
    src = tmp_path / "asset.bin"
    src.write_bytes(b"engine-bytes")
    digest = hashlib.sha256(b"engine-bytes").hexdigest()
    dest = download(src.as_uri(), tmp_path / "downloaded.bin",
                    expected_sha256=digest)
    assert dest.read_bytes() == b"engine-bytes"
    with pytest.raises(ValueError):
        download(src.as_uri(), tmp_path / "bad.bin", expected_sha256="0" * 64)
