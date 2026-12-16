"""env-prebuild pin audit: section-aware parsing (channels/pip excluded).

Regression for the reviewer-found critical defect: the audit regex treated
`channels:` entries as required packages, so standard channels-bearing
specs were built and then deleted every hourly tick. The audit lives in
scripts/bench-host/check_env_pins.py (imported here as the single source).
"""
from __future__ import annotations

import importlib.util
import pathlib

import pytest

_spec_path = pathlib.Path(__file__).resolve().parents[1] / (
    "scripts/bench-host/check_env_pins.py"
)
_spec = importlib.util.spec_from_file_location("check_env_pins", _spec_path)
check_env_pins = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_env_pins)


def test_channels_entries_are_not_packages():
    spec = (
        "name: samtools\n"
        "channels:\n"
        "  - conda-forge\n"
        "  - bioconda\n"
        "dependencies:\n"
        "  - samtools =1.17\n"
    )
    assert check_env_pins.parse_pins(spec) == {"samtools": "1.17"}


def test_channel_prefixed_and_hyphenated_names():
    # Specs may carry a channel prefix (conda-forge::r-base=4.2.3) and
    # hyphenated package names (r-base, bioconductor-x). The prefix must be
    # stripped and the full name kept — the round-2 fleet sweep found this
    # dialect collapsing every entry into a bogus "conda" pin.
    spec = (
        "channels:\n"
        "  - conda-forge\n"
        "dependencies:\n"
        "  - conda-forge::r-base=4.2.3\n"
        "  - bioconda::bioconductor-x=1.0\n"
        "  - nodefaults\n"  # channel-name-looking entry inside deps is a pin
        "  - samtools =1.17\n"
    )
    pins = check_env_pins.parse_pins(spec)
    assert pins["r-base"] == "4.2.3"
    assert pins["bioconductor-x"] == "1.0"
    assert pins["samtools"] == "1.17"
    assert "conda" not in pins


def test_pip_subsection_entries_are_excluded():
    spec = (
        "name: multiqc\n"
        "dependencies:\n"
        "  - python =3.9\n"
        "  - multiqc =1.13\n"
        "  - pip:\n"
        "      - somepkg ==2.0\n"
        "      - other ==1.0\n"
    )
    pins = check_env_pins.parse_pins(spec)
    assert pins == {"python": "3.9", "multiqc": "1.13"}


def test_verify_accepts_matching_env(tmp_path):
    env = tmp_path / "samtools-abc12345"
    (env / "conda-meta").mkdir(parents=True)
    (env / "conda-meta" / "samtools-1.17-0.json").write_text(
        '{"name": "samtools", "version": "1.17"}'
    )
    spec = (
        "name: samtools\n"
        "channels:\n"
        "  - conda-forge\n"
        "dependencies:\n"
        "  - samtools =1.17\n"
    )
    sp = tmp_path / "spec.yaml"
    sp.write_text(spec)
    assert check_env_pins.verify(env, sp) is True


def test_verify_rejects_wrong_version(tmp_path):
    env = tmp_path / "samtools-abc12345"
    (env / "conda-meta").mkdir(parents=True)
    (env / "conda-meta" / "samtools-1.16-0.json").write_text(
        '{"name": "samtools", "version": "1.16"}'
    )
    sp = tmp_path / "spec.yaml"
    sp.write_text(
        "name: samtools\n"
        "dependencies:\n"
        "  - samtools =1.17\n"
    )
    assert check_env_pins.verify(env, sp) is False


def test_verify_accepts_r_underscore_version(tmp_path):
    """R packages normalise dots to underscores in conda-meta (2.2_63);
    a spec pin of 2.2.63 must still resolve."""
    env = tmp_path / "deseq2-abc12345"
    (env / "conda-meta").mkdir(parents=True)
    (env / "conda-meta" / "r-ashr-2.2_63-0.json").write_text(
        '{"name": "r-ashr", "version": "2.2_63"}'
    )
    sp = tmp_path / "spec.yaml"
    sp.write_text(
        "name: deseq2\n"
        "dependencies:\n"
        "  - r-ashr =2.2.63\n"
        "  - python =3.11\n"
    )
    (env / "conda-meta" / "python-3.11.9-0.json").write_text(
        '{"name": "python", "version": "3.11.9"}'
    )
    assert check_env_pins.verify(env, sp) is True


def test_build_string_pins_audit_by_version_only():
    # conda's name=version=build form: the audit must compare the VERSION
    # only (ignoring the build string), else 5 catalog specs fail forever.
    spec = ("dependencies:\n"
            "  - bowtie2=2.5.1=h5f8b6f\n"
            "  - rastair=1.0=py39h123\n")
    pins = check_env_pins.parse_pins(spec)
    assert pins == {"bowtie2": "2.5.1", "rastair": "1.0"}


PIN_MATRIX = [
    ("1.4.4-0", "1.4.4", True),
    ("1.4.4-0", "1.4.4.1", False),
    ("1.4.4-0", "1.4.4-01", False),
    ("1.4.4-0", "1.4.4.0", True),
    ("1.4.4-0", "1.4.4-0.1", True),
    ("1.4.4-0", "1.4.4.0.1", True),
    ("1.0-rc1", "1.0-rc1", True),
    ("1.0-rc1", "1.0rc1", False),
    ("1.0-rc1", "1.0.rc1", True),
    ("1.0-rc1", "1.0-rc1.1", True),
    ("1.0-rc1", "1.0-rc2", False),
    ("1.0-rc1", "1.0.5", False),
    ("2020-01-01", "2020-01-01", True),
    ("2020-01-01", "2020.05.05", False),
    ("1.0+abc", "1.0abc", False),
    ("1.0+abc", "1.0+abc", True),
    ("1.17", "1.17", True),
    ("1.17", "1.17.1", True),
    ("1.17", "1.170", False),
    ("==1.17", "1.17", True),
    ("==1.17", "1.17.1", False),
    ("==1.17", "1.16", False),
    ("==abc", "abc", True),
    ("==abc", "1.0", False),
    ("==v1.0", "v1.0", True),
    ("==v1.0", "1.0", False),
    ("1.0.*", "1.0.5", True),
    ("1.0.*", "1.4.4", False),
    ("1.0.0.*", "1.0", True),
    ("1.0.0.*", "1.0.5", False),
    ("2.2.63", "2.2_63", True),
    # invalid specs must fail closed
    ("1.**", "1.2", False),
    ("1.0!!!", "1.0.5", False),
    ("1.0..2", "1.0.2", False),
]


def test_dash_exact_wildcard_pins_fallback(monkeypatch):
    monkeypatch.setattr(check_env_pins, "_CONDA_VERSION_SPEC_CLASS", False)
    for pin, have, want in PIN_MATRIX:
        assert check_env_pins._version_matches(pin, have) is want, (pin, have)


def test_dash_exact_wildcard_pins_conda(monkeypatch):
    try:
        from conda.models.version import VersionSpec
    except Exception:
        pytest.skip("conda not installed in this test environment")
    monkeypatch.setattr(check_env_pins, "_CONDA_VERSION_SPEC_CLASS",
                        VersionSpec)
    for pin, have, want in PIN_MATRIX:
        assert check_env_pins._version_matches(pin, have) is want, (pin, have)


def test_conda_branch_plumbing_and_invalid_spec(monkeypatch):
    """Exercise the conda branch even where conda is not installed, and
    ensure an invalid spec fails closed instead of using the fallback."""
    seen = []

    class RecVS:
        def __init__(self, text):
            seen.append(text)
            self.text = text

        def match(self, have):
            return self.text == "1.4.4-0.*" and have == "1.4.4"

    monkeypatch.setattr(check_env_pins, "_CONDA_VERSION_SPEC_CLASS", RecVS)
    assert check_env_pins._version_matches("1.4.4-0", "1.4.4") is True
    assert seen == ["1.4.4-0.*"]
    seen.clear()
    check_env_pins._version_matches("==1.17", "1.17")
    check_env_pins._version_matches("1.0.*", "1.0.5")
    assert seen == ["1.17", "1.0.*"]

    class Boom:
        def __init__(self, text):
            raise ValueError("bad spec")

    monkeypatch.setattr(check_env_pins, "_CONDA_VERSION_SPEC_CLASS", Boom)
    assert check_env_pins._version_matches("1.4.4-0", "1.4.4") is False


def test_exact_and_fallback_verify_env(tmp_path, monkeypatch):
    spec = ("name: metabinner\n"
            "dependencies:\n"
            "  - bioconda::metabinner=1.4.4-0\n"
            "  - python==3.11\n")
    assert check_env_pins.parse_pins(spec) == {
        "metabinner": "1.4.4-0", "python": "==3.11"}
    for mode in ("fallback", "conda"):
        if mode == "fallback":
            monkeypatch.setattr(check_env_pins, "_CONDA_VERSION_SPEC_CLASS",
                                False)
        else:
            try:
                from conda.models.version import VersionSpec
            except Exception:
                continue
            monkeypatch.setattr(check_env_pins, "_CONDA_VERSION_SPEC_CLASS",
                                VersionSpec)
        # Good env: metabinner 1.4.4 + python 3.11 matches both pins.
        env = tmp_path / f"good-{mode}"
        (env / "conda-meta").mkdir(parents=True)
        (env / "conda-meta" / "metabinner-1.4.4-0.json").write_text(
            '{"name": "metabinner", "version": "1.4.4"}')
        (env / "conda-meta" / "python-3.11-0.json").write_text(
            '{"name": "python", "version": "3.11"}')
        sp = tmp_path / "envs" / "metabinner.yaml"
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(spec)
        assert check_env_pins.verify(env, sp) is True
        # Exact python==3.11 must reject unrelated versions (3.10 env was
        # a presence-only false green before == parsing; 3.11.9 too).
        for wrong in ("3.10.1", "3.11.9"):
            for f in (env / "conda-meta").glob("python-*.json"):
                f.unlink()
            (env / "conda-meta" / f"python-{wrong}-0.json").write_text(
                f'{{"name": "python", "version": "{wrong}"}}')
            assert check_env_pins.verify(env, sp) is False, wrong


def test_alleleome_and_alpha_exact_pin_parsing():
    spec = ("name: alleleome\n"
            "dependencies:\n"
            "  - python==3.11\n"
            "  - mafft==7.505\n"
            "  - blast==2.14.0\n"
            "  - bioconda::tool==abc\n")
    assert check_env_pins.parse_pins(spec) == {
        "python": "==3.11", "mafft": "==7.505",
        "blast": "==2.14.0", "tool": "==abc"}


def test_spec_env_name_mirrors_engine_rules(tmp_path):
    """The stem must match the engine's conda_env_name_from_spec rules."""
    def nm(text):
        sp = tmp_path / "s.yaml"
        sp.write_text(text)
        return check_env_pins.spec_env_name(sp)

    assert nm("name: erv-fastp\ndependencies: []\n") == "erv-fastp"
    assert nm('name: "quoted-name"\n') == "quoted-name"
    assert nm("name : spaced\n") == "spaced"
    assert nm("# c\nname:   padded   \n") == "padded"
    assert nm("dependencies:\n  - name: nested\n") == "s"   # indented ignored
    assert nm("name: bad.name\n") == "s"                      # invalid -> stem
    assert nm("dependencies: []\n") == "s"                    # absent -> stem
