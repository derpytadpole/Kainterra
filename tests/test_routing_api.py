import pytest

import routing_api
from routing_api import GraphHopperError
from tests.conftest import fake_path

START = "14.609600,120.989400"
END = "14.612525,120.989055"


def test_format_duration():
    assert routing_api.format_duration(30_000) == "< 1 min"
    assert routing_api.format_duration(8 * 60_000) == "8 min"
    assert routing_api.format_duration(65 * 60_000) == "1 h 05 min"


def test_distance_km_is_zero_for_the_same_point_and_about_right_otherwise():
    assert routing_api.distance_km(START, START) == pytest.approx(0)
    assert routing_api.distance_km("14.0,121.0", "15.0,121.0") == pytest.approx(111.2, abs=0.5)


def test_get_route_converts_units_and_flips_coordinates(fake_graphhopper):
    route = routing_api.get_route(START, END, "foot", "km")
    assert route["distance"] == 1.0
    assert route["duration"] == "12 min"
    assert route["points"][0] == [14.60, 120.98]  # [lat, lng] for Leaflet
    assert route["steps"][0]["text"] == "Continue"

    miles = routing_api.get_route(START, END, "foot", "mi")
    assert miles["distance"] == pytest.approx(0.621, abs=0.001)


def test_get_route_is_cached_so_changing_units_costs_no_extra_call(fake_graphhopper):
    routing_api.get_route(START, END, "foot", "km")
    routing_api.get_route(START, END, "foot", "mi")
    assert len(fake_graphhopper.calls) == 1


def test_missing_key_gives_a_clear_503(monkeypatch):
    monkeypatch.setattr(routing_api, "has_key", lambda: False)
    with pytest.raises(GraphHopperError) as error:
        routing_api.get_route(START, END)
    assert error.value.status == 503
    assert "GRAPHHOPPER_KEY" in error.value.message


def test_compare_routes_returns_all_three_profiles(fake_graphhopper):
    result = routing_api.compare_routes(START, END, "km")
    assert [o["profile"] for o in result["options"]] == ["foot", "bike", "car"]
    assert [o["label"] for o in result["options"]] == ["Walk", "Bike", "Drive"]
    assert result["options"][0]["duration"] == "12 min"
    assert result["options"][2]["duration"] == "4 min"
    assert result["options"][2]["distance"] == 2.5


def test_compare_routes_survives_one_profile_failing(fake_graphhopper):
    fake_graphhopper.paths["bike"] = GraphHopperError("No bike path.", 404)
    result = routing_api.compare_routes(START, END)
    bike = result["options"][1]
    assert bike["error"] == "No bike path."
    assert "duration" in result["options"][0]


def test_compare_routes_raises_when_every_profile_fails(fake_graphhopper):
    for profile in ("foot", "bike", "car"):
        fake_graphhopper.paths[profile] = GraphHopperError("Down.", 502)
    with pytest.raises(GraphHopperError):
        routing_api.compare_routes(START, END)


def test_crawl_adds_up_the_legs(fake_graphhopper):
    stops = [START, END, "14.608320,120.991562"]
    crawl = routing_api.get_crawl(stops, "foot", "km")
    assert len(crawl["legs"]) == 2
    assert crawl["distance"] == 2.0
    assert crawl["duration_ms"] == 1_440_000
    assert crawl["duration"] == "24 min"
    assert len(crawl["points"]) == 4


def test_crawl_needs_two_stops():
    with pytest.raises(ValueError):
        routing_api.get_crawl([START])


def test_one_leg_failing_fails_the_crawl(fake_graphhopper):
    fake_graphhopper.paths["foot"] = GraphHopperError("No route found.", 404)
    with pytest.raises(GraphHopperError):
        routing_api.get_crawl([START, END])


def test_empty_paths_mean_no_route(monkeypatch):
    monkeypatch.setattr(routing_api, "has_key", lambda: True)
    monkeypatch.setattr(routing_api, "_get", lambda url, params: {"paths": []})
    with pytest.raises(GraphHopperError) as error:
        routing_api.get_route(START, END)
    assert error.value.status == 404
