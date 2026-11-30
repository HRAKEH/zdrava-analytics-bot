from datetime import date
from decimal import Decimal
import json
import pytest
from app.products import LANDINGS, PATHS, PRODUCTS
from app.services.metrika import _filter_for
from app.services.preferences import CampaignAssignments
from app.storage import JsonStore
from app.bot import SPEND_PRODUCTS
from app.services.manager_ui import DIRECT_MENU

@pytest.mark.parametrize("key,path", [
    ("mikozacid", "/mikozacid/"), ("hot_ice", "/hot-ice/"),
    ("micolamisil", "/micolamisil/"), ("rusvita_orto", "/rusvita-orto/"),
])
def test_landing_paths_and_menus(key, path):
    assert path in PATHS
    assert LANDINGS[key][1] == "zdrava.top" + path
    assert _filter_for(key) == "ym:pv:URL=@'zdrava.top" + path + "'"
    assert any(b.callback_data == "spend:product:" + key
               for row in SPEND_PRODUCTS.inline_keyboard for b in row)
    assert any(b.callback_data == "direct:product:" + key + ":0"
               for row in DIRECT_MENU.inline_keyboard for b in row)

def test_old_assignments_and_expenses_preserved(tmp_path):
    store = JsonStore(tmp_path)
    store.write("direct_campaigns.json", {"mikozacid": [123], "hot_ice": [456]})
    mapping = CampaignAssignments(store)
    assert mapping.get() == {"mikozacid": [123], "hot_ice": [456],
                             "micolamisil": [], "rusvita_orto": []}
    mapping.assign("micolamisil", 123)
    assert mapping.get()["mikozacid"] == []
    assert mapping.get()["micolamisil"] == [123]
    assert mapping.get()["hot_ice"] == [456]
    day = "2026-11-09"
    store.set_spend("mikozacid", day, Decimal("10.50"))
    for key in ("micolamisil", "rusvita_orto"):
        assert not store.spend_summary(key, day, day).has_data
        store.set_spend(key, day, Decimal("1.25"))
        assert store.spend_summary(key, day, day).recorded_amount == Decimal("1.25")
        assert store.delete_spend(key, day)
        assert not store.spend_summary(key, day, day).has_data
    assert store.spend_summary("mikozacid", day, day).recorded_amount == Decimal("10.50")
