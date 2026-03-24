"""Smoke tests for the pypsatopo refactored package."""

import os
import pytest
import pypsa
import pypsatopo
from pypsatopo.models import BusData


@pytest.fixture
def dummy_network():
    """Create a minimal PyPSA network for testing."""
    n = pypsa.Network(name="Test Network")
    n.add("Bus", "electricity")
    n.add("Bus", "hydrogen")
    n.add("Generator", "wind", bus="electricity")
    n.add("Load", "demand", bus="electricity")
    n.add("Link", "electrolysis", bus0="electricity", bus1="hydrogen")
    return n


@pytest.fixture
def output_dir(tmp_path):
    """Provide a temporary directory for output files."""
    return tmp_path


def _generate_to(network, output_dir, filename="test.svg", **kwargs):
    """Helper to run generate() with output directed to tmp_path."""
    path = str(output_dir / filename)
    try:
        pypsatopo.generate(network, file_output=path, **kwargs)
    except FileNotFoundError:
        # graphviz dot not installed — logic still ran successfully
        pass
    return path


class TestImports:
    def test_import_public_api(self):
        """All public names from __init__.py should be importable."""
        assert callable(pypsatopo.generate)
        assert isinstance(pypsatopo.FILE_OUTPUT, str)
        assert isinstance(pypsatopo.FILE_FORMAT, str)
        assert isinstance(pypsatopo.DOT_REPRESENTATION, dict)
        assert isinstance(pypsatopo.BUS_COLOR, str)
        assert isinstance(pypsatopo.TEXT_FONT, str)
        assert isinstance(pypsatopo.TEXT_SIZE, (int, float))
        assert isinstance(pypsatopo.MARGIN, (int, float))

    def test_dataclass_defaults(self):
        """BusData should have sensible defaults."""
        bus = BusData()
        assert bus.selected is False
        assert bus.missing is False
        assert bus.generators == []
        assert bus.loads == []
        assert bus.stores == []
        assert bus.storage_units == []
        assert bus.links == []
        assert bus.multi_link_trunks == []
        assert bus.multi_link_branches == []
        assert bus.lines == []


class TestGenerate:
    def test_generate_dummy_network(self, output_dir):
        """generate() with a dummy network should produce a DOT file."""
        n = pypsa.Network(name="Dummy")
        n.add("Bus", "elec")
        n.add("Generator", "gen", bus="elec")
        path = _generate_to(n, output_dir)
        dot_path = str(output_dir / "test.dot")
        assert os.path.exists(dot_path)

    def test_generate_with_pypsa_network(self, dummy_network, output_dir):
        """generate() should accept a pypsa.Network object."""
        path = _generate_to(dummy_network, output_dir)
        dot_path = str(output_dir / "test.dot")
        assert os.path.exists(dot_path)

    def test_generate_reentrant(self, dummy_network, output_dir):
        """Calling generate() twice should produce identical DOT output."""
        path = str(output_dir / "reentrant.svg")
        dots = []
        for _ in range(2):
            try:
                pypsatopo.generate(dummy_network, file_output=path)
            except FileNotFoundError:
                pass
            dot_path = str(output_dir / "reentrant.dot")
            with open(dot_path) as f:
                lines = f.readlines()
            # Strip timestamp line (line 2) before comparing
            dots.append(lines[:1] + lines[2:])
        assert dots[0] == dots[1]


class TestBugFixRegressions:
    def test_focus_single_bus_string(self, dummy_network, output_dir):
        """Bug 1 regression: generate(focus='string') should not crash."""
        _generate_to(dummy_network, output_dir, focus="electricity")

    def test_broken_missing_flag(self, dummy_network, output_dir):
        """Bug 2 regression: broken_missing=True should not crash."""
        _generate_to(dummy_network, output_dir, broken_missing=True)

    def test_focus_with_broken_missing(self, dummy_network, output_dir):
        """Combined edge case: focus + broken_missing together."""
        _generate_to(
            dummy_network, output_dir,
            focus="electricity", broken_missing=True
        )
