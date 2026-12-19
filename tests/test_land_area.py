"""Land area reads as a published figure, not as a survey measurement."""

from pathlib import Path

from chatbot.app.generation.answer_builder import _format_profile
from src.inference.land_area import area_phrase, published_count

DOSSIERS = Path(__file__).resolve().parents[1] / "app_data" / "files"


def test_a_published_acre_figure_is_recovered_from_the_stored_area():
    assert published_count(161874.0) == (40, "acres")
    assert published_count(141640.0) == (35, "acres")


def test_a_published_feddan_figure_is_recovered_from_the_stored_area():
    assert published_count(168033.0) == (40, "feddan")
    assert published_count(96619.0) == (23, "feddan")
    assert published_count(94519.0) == (22.5, "feddan")


def test_an_area_without_a_published_unit_gets_no_count():
    assert published_count(90824.0) is None
    assert published_count(None) is None


def test_the_area_reads_as_approximate_with_its_published_count():
    assert area_phrase(161874.0) == "نحو 161,874 م² (40 acres)"
    assert area_phrase(94519.0) == "نحو 94,519 م² (22.5 feddan)"
    assert area_phrase(90824.0) == "نحو 90,824 م²"
    assert area_phrase(None) == "غير متاح"


def test_the_chatbot_states_the_published_count_and_its_origin():
    lines = _format_profile({"land_area_m2": 161874.0, "land_area_origin": "real"})
    land = [line for line in lines if line.startswith("- مساحة الأرض")]

    assert land == ["- مساحة الأرض: نحو 161,874 م² (40 acres) — بيانات منشورة"]


def test_the_served_dossiers_state_the_area_as_published():
    files = sorted(DOSSIERS.glob("C*_inspection.html"))

    assert files

    for path in files:
        text = path.read_text(encoding="utf-8")

        assert "بمساحة أرض معتمدة" not in text, path.name
        assert "بمساحة أرض معلنة نحو" in text, path.name
