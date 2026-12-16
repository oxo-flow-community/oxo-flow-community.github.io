"""env-prebuild pin audit: section-aware parsing (channels/pip excluded).

Regression for the reviewer-found critical defect: the audit regex treated
`channels:` entries as required packages, so standard channels-bearing
specs were built and then deleted every hourly tick. The audit lives in
scripts/bench-host/check_env_pins.py (imported here as the single source).
"""
from __future__ import annotations

import importlib.util
import pathlib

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


def test_single_equals_dash_version_semantics(tmp_path):
    # conda parses name=1.4.4-0 as the fuzzy version 1.4.4-0.*, whose
    # VersionOrder matches 1.4.4 (metabinner env). Keep the '-' verbatim;
    # a real dash version (1.0-rc1, 2020-01-01) must not false-green 1.0.5.
    spec = ("name: metabinner\n"
            "dependencies:\n"
            "  - bioconda::metabinner=1.4.4-0\n")
    assert check_env_pins.parse_pins(spec) == {"metabinner": "1.4.4-0"}
    for use_conda in (True, False):
        orig = check_env_pins._CondaVersionSpec
        if not use_conda:
            check_env_pins._CondaVersionSpec = None
        try:
            env = tmp_path / f"metabinner-{use_conda}"
            (env / "conda-meta").mkdir(parents=True)
            (env / "conda-meta" / "metabinner-1.4.4-hdfd78af_1.json").write_text(
                '{"name": "metabinner", "version": "1.4.4"}')
            sp = tmp_path / "envs" / "metabinner.yaml"
            sp.parent.mkdir(parents=True, exist_ok=True)
            sp.write_text(spec)
            assert check_env_pins.verify(env, sp) is True
            # Real dash-pinned versions must reject an unrelated version.
            bad = tmp_path / f"envs-{use_conda}"
            (bad / "conda-meta").mkdir(parents=True)
            (bad / "conda-meta" / "foo-1.0.5-0.json").write_text(
                '{"name": "foo", "version": "1.0.5"}')
            for pin, have, want in (
                ("foo=1.0-rc1", "1.0-rc1", True),
                ("foo=1.0-rc1", "1.0.5", False),
                ("foo=2020-01-01", "2020-05-05", False),
                ("samtools=1.17", "1.170", False),
                ("samtools=1.17", "1.17.1", True),
            ):
                sp.write_text(f"name: {pin.split('=')[0]}\n"
                              f"dependencies:\n  - {pin}\n")
                (bad / "conda-meta").mkdir(exist_ok=True)
                for f in (bad / "conda-meta").glob("*.json"):
                    f.unlink()
                nm = pin.split("=")[0]
                (bad / "conda-meta" / f"{nm}-{have}-0.json").write_text(
                    f'{{"name": "{nm}", "version": "{have}"}}')
                assert check_env_pins.verify(bad, sp) is want, (
                    use_conda, pin, have, want)
        finally:
            check_env_pins._CondaVersionSpec = orig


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
