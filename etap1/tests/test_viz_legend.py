"""Wspólna interaktywna legenda mapy (src.viz.add_toggle_legend) - używana przez Etap 1 i Etap 2."""
import folium

from src import viz


def test_toggle_legend_rows_registry_and_title():
    m = folium.Map(location=[52.2, 16.2], zoom_start=15, tiles=None)
    groups = {k: folium.FeatureGroup(k, control=False).add_to(m) for k in ("zone", "track")}
    legend = [("zone", "strefa", "line", "yellow", "solid", 3), ("track", "ślad", "line", "white", "solid", 5),
              ("drops", "brak warstwy - pominięta", "dot", "green", "", 0)]
    viz.add_toggle_legend(m, groups, legend, "<b>TYTUŁ</b>")
    html = m.get_root().render()
    assert html.count("aklToggle('zone'") == 1 and html.count("aklToggle('track'") == 1
    assert "brak warstwy" not in html                          # pozycja bez warstwy pominięta
    assert f"'zone': {groups['zone'].get_name()}" in html      # rejestr warstw w skrypcie
    assert "id='akl-legend'" in html and "<b>TYTUŁ</b>" in html


def test_toggle_legend_without_title():
    m = folium.Map(location=[52.2, 16.2], zoom_start=15, tiles=None)
    g = {"zone": folium.FeatureGroup("z", control=False).add_to(m)}
    viz.add_toggle_legend(m, g, [("zone", "strefa", "line", "yellow", "solid", 3)])
    html = m.get_root().render()
    assert "id='akl-legend'" in html and "top:10px;left:50px" not in html
