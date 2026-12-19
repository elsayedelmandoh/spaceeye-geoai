import pandas as pd

import app


def test_v7_generated_paths_are_refused_in_track_a():
    for rel in ("what_if/S3/who_moved_and_why.csv", "tables/current/ml_current.parquet",
                "training/ml_dataset_extended.parquet", "docs/CURRENT_MODEL_METRICS.csv"):
        assert app.is_generated_path(rel)
    assert not app.is_generated_path("real/kpi_values.parquet")


def test_capacity_view_lists_joins_and_leaves_with_the_short_english_reason():
    raw = pd.DataFrame({
        "quarter": ["2026Q2", "2026Q3", "2026Q3", "2026Q3"],
        "code": ["C03", "C03", "C12", "C18"],
        "selected": [False, False, True, True],
        "selection_changed": [True, True, True, False],
    })
    reasons = {"C03": "Level 3: no building activity for 6 quarter(s) (activity score 0.24); handover announced; "
                      "observation complete (27 images in the quarter)."}
    view, label = app.whatif_view(raw, reasons)
    assert label == "2026Q3"
    assert list(view["change"]) == ["leaves the list", "joins the list", "unchanged"]
    assert view.loc[0, "reason"] == "no new building activity for 6 quarters; handover announced"


def test_land_area_tile_states_the_published_count_not_a_feddan_conversion():
    scene7 = pd.Series({"land_area_m2": 161874.0, "land_area_origin": "real"})
    venia = pd.Series({"land_area_m2": 168033.0, "land_area_origin": "real"})
    loft = pd.Series({"land_area_m2": 94519.0, "land_area_origin": "real"})
    generated = pd.Series({"land_area_m2": 90824.0, "land_area_origin": "generated"})

    assert app.land_area_tile(scene7) == ("about 161,874 m²", "40 acres published, converted")
    assert app.land_area_tile(venia) == ("about 168,033 m²", "40 feddan published, converted")
    assert app.land_area_tile(loft) == ("about 94,519 m²", "22.5 feddan published, converted")
    assert app.land_area_tile(generated) == ("not published", "generated on other screens")

    value, caption = app.land_area_tile(scene7)
    assert value.startswith("about ") and value.endswith(" m²")
    assert "39" not in value and "feddan" not in value
    assert caption.startswith("40 acres")
