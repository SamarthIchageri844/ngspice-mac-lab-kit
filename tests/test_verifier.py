import pytest
from labkit.verifier import SpecVerifier

def test_verify_spec_dc_voltage():
    spec = {
        "circuit_name": "test_div",
        "checks": [
            {
                "metric": "dc_voltage",
                "node": "out",
                "target": 5.0,
                "tolerance": 0.1,
                "operator": "approx"
            }
        ]
    }
    sim_results = {"out": 5.02}
    report = SpecVerifier.verify_spec(spec, sim_results)
    assert report["passed"] is True

def test_verify_spec_fail():
    spec = {
        "circuit_name": "test_div",
        "checks": [
            {
                "metric": "dc_voltage",
                "node": "out",
                "target": 5.0,
                "tolerance": 0.01,
                "operator": "approx"
            }
        ]
    }
    sim_results = {"out": 4.5}
    report = SpecVerifier.verify_spec(spec, sim_results)
    assert report["passed"] is False
