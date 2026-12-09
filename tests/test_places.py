import food_places


def test_every_place_has_the_fields_the_page_needs():
    for place in food_places.FOOD_PLACES:
        for field in ("id", "name", "type", "budget", "address", "location"):
            assert place.get(field), f"{place.get('name')} is missing {field}"


def test_ids_are_unique():
    ids = [p["id"] for p in food_places.FOOD_PLACES]
    assert len(ids) == len(set(ids))


def test_every_budget_is_a_known_range():
    assert {p["budget"] for p in food_places.FOOD_PLACES} <= set(food_places.BUDGET_RANGES)


def test_every_location_is_a_lat_lng_near_ust():
    for place in food_places.FOOD_PLACES:
        lat, lng = map(float, place["location"].split(","))
        assert 14.5 < lat < 14.7 and 120.9 < lng < 121.1, place["name"]


def test_slug_makes_stable_ids():
    assert food_places._slug("John Ken's Tapsilogan") == "john-ken-s-tapsilogan"


def test_get_place_finds_by_id_and_returns_none_otherwise():
    assert food_places.get_place("jollibee")["name"] == "Jollibee"
    assert food_places.get_place("no-such-place") is None


def test_food_types_are_sorted_and_unique():
    types = food_places.get_food_types()
    assert types == sorted(set(types))
    assert "Coffee" in types


def test_filter_by_type_is_case_insensitive():
    coffee = food_places.filter_places(food_type="coffee")
    assert coffee and all(p["type"] == "Coffee" for p in coffee)


def test_filter_by_budget_and_type_together():
    results = food_places.filter_places(food_type="Pizza", budget="Over ₱300")
    assert results and all(p["type"] == "Pizza" and p["budget"] == "Over ₱300" for p in results)


def test_no_filters_returns_everything():
    assert len(food_places.filter_places()) == len(food_places.FOOD_PLACES)


def test_close_checks_distance_in_meters():
    assert food_places._close("14.6096,120.9894", "14.6097,120.9894")
    assert not food_places._close("14.6096,120.9894", "14.7096,120.9894")
