"""Shared test setup. No test talks to the real GraphHopper API or needs a key."""

import pytest

import app as app_module
import routing_api


def fake_path(distance=1000.0, time=600_000):
    """A GraphHopper-style path: a straight 2-point line with one instruction."""
    return {
        "distance": distance,
        "time": time,
        "bbox": [120.98, 14.60, 120.99, 14.61],
        "points": {"coordinates": [[120.98, 14.60], [120.99, 14.61]]},
        "instructions": [
            {"text": "Continue", "distance": distance, "time": time, "sign": 0, "interval": [0, 1]},
        ],
    }


@pytest.fixture(autouse=True)
def clear_caches():
    """The routing functions are cached; start every test clean."""
    for func in (routing_api._route_path, routing_api._search, routing_api.reverse_geocode):
        func.cache_clear()
    yield


@pytest.fixture
def fake_graphhopper(monkeypatch):
    """Pretend there is a key and answer GraphHopper calls from a dict of paths per profile."""
    monkeypatch.setattr(routing_api, "has_key", lambda: True)
    calls = []
    paths = {"foot": fake_path(1000, 720_000), "bike": fake_path(1200, 300_000), "car": fake_path(2500, 240_000)}

    def fake_get(url, params):
        params = dict(params) if not isinstance(params, dict) else params
        calls.append(params)
        profile = params.get("profile")
        value = paths[profile]
        if isinstance(value, Exception):
            raise value
        return {"paths": [value]}

    monkeypatch.setattr(routing_api, "_get", fake_get)
    fake_get.paths = paths
    fake_get.calls = calls
    return fake_get


@pytest.fixture
def client():
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()
