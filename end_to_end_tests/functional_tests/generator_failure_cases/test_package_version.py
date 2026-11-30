import tomllib

import pytest

from end_to_end_tests.generated_client import generate_client_from_inline_spec

SPEC = """
info:
  title: Slurm API
  version: dbv0.0.37
"""
CONFIG = "post_hooks: []\n"


@pytest.mark.parametrize("meta", ("poetry", "pdm", "setup", "uv"))
def test_invalid_package_version_warns(meta):
    with generate_client_from_inline_spec(SPEC, config=CONFIG, extra_args=[f"--meta={meta}"]) as generated_client:
        result = generated_client.generator_result
        assert result.exit_code == 0
        assert result.stderr.count("Invalid Python package version") == 1
        assert "dbv0.0.37" in result.stderr
        assert "PEP 440" in result.stderr
        assert "package_version_override" in result.stderr


def test_invalid_package_version_can_fail_on_warning():
    with generate_client_from_inline_spec(
        SPEC, config=CONFIG, extra_args=["--fail-on-warning"], raise_on_error=False
    ) as generated_client:
        result = generated_client.generator_result
        assert result.exit_code == 1
        assert "package_version_override" in result.stderr


def test_package_version_override_accepts_valid_python_version():
    with generate_client_from_inline_spec(
        SPEC, config=CONFIG + 'package_version_override: "0.0.37"', extra_args=["--meta=uv"]
    ) as generated_client:
        metadata = tomllib.loads((generated_client.output_path / "pyproject.toml").read_text())
        assert metadata["project"]["version"] == "0.0.37"
        assert "PEP 440" not in generated_client.generator_result.stderr


def test_invalid_package_version_without_metadata_does_not_warn():
    with generate_client_from_inline_spec(SPEC, config=CONFIG, extra_args=["--meta=none"]) as generated_client:
        assert "PEP 440" not in generated_client.generator_result.stderr
        assert not (generated_client.output_path / "pyproject.toml").exists()


def test_custom_metadata_can_supply_its_own_version(tmp_path):
    (tmp_path / "pyproject.toml.jinja").write_text('[project]\nname = "slurm-api-client"\nversion = "1.0"\n')
    with generate_client_from_inline_spec(
        SPEC, config=CONFIG, extra_args=["--custom-template-path", str(tmp_path)]
    ) as generated_client:
        metadata = tomllib.loads((generated_client.output_path / "pyproject.toml").read_text())
        assert metadata["project"]["version"] == "1.0"
        assert "PEP 440" not in generated_client.generator_result.stderr


def test_unrelated_custom_template_keeps_builtin_metadata_warning(tmp_path):
    (tmp_path / "README.md.jinja").write_text("Custom documentation\n")
    with generate_client_from_inline_spec(
        SPEC, config=CONFIG, extra_args=["--custom-template-path", str(tmp_path)]
    ) as generated_client:
        assert (generated_client.output_path / "README.md").read_text() == "Custom documentation\n"
        assert "package_version_override" in generated_client.generator_result.stderr


def test_invalid_package_version_override_warns_about_effective_version():
    with generate_client_from_inline_spec(
        SPEC.replace("dbv0.0.37", '"1.0"'),
        config=CONFIG + 'package_version_override: "not-a-version"',
    ) as generated_client:
        assert "not-a-version" in generated_client.generator_result.stderr
        assert "package_version_override" in generated_client.generator_result.stderr


@pytest.mark.parametrize("version", ("v0.0.37", "1!2.0rc1.post2.dev3+build.7"))
def test_valid_api_versions_keep_their_spelling(version):
    with generate_client_from_inline_spec(
        SPEC.replace("dbv0.0.37", f'"{version}"'), config=CONFIG, extra_args=["--meta=uv"]
    ) as generated_client:
        metadata = tomllib.loads((generated_client.output_path / "pyproject.toml").read_text())
        assert metadata["project"]["version"] == version
        assert "PEP 440" not in generated_client.generator_result.stderr
