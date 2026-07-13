"""Smoke tests for basic package functionality."""

import pytest


def test_package_import():
    """Test that sim2real_engine can be imported."""
    import sim2real_engine

    assert sim2real_engine is not None


def test_package_version():
    """Test that package version is correctly set."""
    import sim2real_engine

    assert sim2real_engine.__version__ == "0.1.0"


@pytest.mark.smoke
def test_smoke_basic():
    """Basic smoke test."""
    assert True
