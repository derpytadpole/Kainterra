import pytest

import app as app_module
from routing_api import GraphHopperError


# ---------------------------------------------------------------- parse_point

@pytest.mark.parametrize("text", ["14.6096,120.9894", " 14.6096 , 120.9894 ", "14,120"])
def test_parse_point_accepts_lat_lng(text):
    assert app_module.parse_point(text).count(",") == 1


@pytest.mark.parametrize("text", [None, "", "hello", "14.6", "91,120", "14,181", "14.6;120.9"])
def test_parse_point_rejects_bad_input(text):
    with pytest.raises(app_module.InputError):
        app_module.parse_point(text)


def test_parse_point_normalizes_to_six_decimals():
    assert app_module.parse_point("14.6096,120.9894") == "14.609600,120.989400"


# ---------------------------------------------------------------- pages and places

def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Kainterra" in response.data


def test_places_returns_everything_with_counts(client):
    data = client.get("/api/places").get_json()
    assert data["total"] == len(data["places"]) > 0
    assert sum(data["counts"].values()) == data["total"]


def test_places_can_be_filtered(client):
    data = client.get("/api/places", query_string={"type": "Pizza"}).get_json()
    assert data["total"] > 0
    assert {p["type"] for p in data["places"]} == {"Pizza"}


def test_places_rejects_unknown_filters(client):
    assert client.get("/api/places?type=Sushi-in-space").status_code == 400
    assert client.get("/api/places?budget=free").status_code == 400


def test_unknown_api_paths_answer_in_json(client):
    response = client.get("/api/nope")
    assert response.status_code == 404
    assert "error" in response.get_json()


# ---------------------------------------------------------------- route

def test_route_works(client, fake_graphhopper):
    response = client.post("/api/route", json={"place_id": "jollibee", "profile": "bike", "unit": "mi"})
    assert response.status_code == 200
    assert response.get_json()["profile"] == "bike"


@pytest.mark.parametrize("body", [
    {"place_id": "jollibee", "profile": "rocket"},
    {"place_id": "jollibee", "unit": "furlongs"},
    {"place_id": "not-a-place"},
    {"destination": "nonsense"},
    {"start": "14.612525,120.989055", "destination": "14.612525,120.989055"},
    {},
])
def test_route_rejects_bad_requests(client, fake_graphhopper, body):
    response = client.post("/api/route", json=body)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_route_requires_json(client):
    assert client.post("/api/route", data="not json").status_code == 400


def test_graphhopper_errors_become_json_with_their_status(client, monkeypatch):
    def boom(*args, **kwargs):
        raise GraphHopperError("Slow down.", 429)
    monkeypatch.setattr(app_module.routing_api, "get_route", boom)
    response = client.post("/api/route", json={"place_id": "jollibee"})
    assert response.status_code == 429
    assert response.get_json() == {"error": "Slow down."}


def test_missing_key_is_a_503_not_a_crash(client, monkeypatch):
    monkeypatch.setattr(app_module.routing_api, "has_key", lambda: False)
    response = client.post("/api/route", json={"place_id": "jollibee"})
    assert response.status_code == 503


# ---------------------------------------------------------------- search and reverse

def test_search_validates_the_query(client):
    assert client.get("/api/search?q=a").status_code == 400
    assert client.get("/api/search?q=" + "x" * 101).status_code == 400


def test_reverse_validates_the_point(client):
    assert client.get("/api/reverse?point=bad").status_code == 400


# ---------------------------------------------------------------- compare (new feature)

def test_compare_returns_three_options(client, fake_graphhopper):
    response = client.post("/api/compare", json={"place_id": "jollibee"})
    assert response.status_code == 200
    options = response.get_json()["options"]
    assert [o["profile"] for o in options] == ["foot", "bike", "car"]


def test_compare_uses_the_chosen_unit(client, fake_graphhopper):
    km = client.post("/api/compare", json={"place_id": "jollibee", "unit": "km"}).get_json()
    mi = client.post("/api/compare", json={"place_id": "jollibee", "unit": "mi"}).get_json()
    assert mi["options"][0]["distance"] < km["options"][0]["distance"]


@pytest.mark.parametrize("body", [{"place_id": "x-not-real"}, {"place_id": "jollibee", "unit": "ft"}, {}])
def test_compare_rejects_bad_requests(client, fake_graphhopper, body):
    assert client.post("/api/compare", json=body).status_code == 400


def test_compare_with_a_failed_profile_still_answers(client, fake_graphhopper):
    fake_graphhopper.paths["car"] = GraphHopperError("No road.", 404)
    options = client.post("/api/compare", json={"place_id": "jollibee"}).get_json()["options"]
    assert "error" in options[2] and "duration" in options[0]


# ---------------------------------------------------------------- crawl (new feature)

def test_crawl_visits_stops_in_order(client, fake_graphhopper):
    response = client.post("/api/crawl", json={"place_ids": ["jollibee", "kfc", "starbucks"]})
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["legs"]) == 3
    assert data["distance"] == 3.0


@pytest.mark.parametrize("body", [
    {},
    {"place_ids": []},
    {"place_ids": "jollibee"},
    {"place_ids": [1, 2]},
    {"place_ids": ["jollibee", "jollibee"]},
    {"place_ids": ["jollibee", "not-real"]},
    {"place_ids": ["jollibee"], "profile": "boat"},
    {"place_ids": ["jollibee"], "unit": "ft"},
    {"place_ids": ["jollibee", "kfc", "starbucks", "serenitea", "zus-coffee", "shakey-s"]},
])
def test_crawl_rejects_bad_requests(client, fake_graphhopper, body):
    response = client.post("/api/crawl", json=body)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_crawl_with_a_single_place_is_one_leg_from_the_start(client, fake_graphhopper):
    data = client.post("/api/crawl", json={"place_ids": ["jollibee"]}).get_json()
    assert len(data["legs"]) == 1
