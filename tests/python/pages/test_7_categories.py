"""Tests of app/pages/7_categories.py (Categories page)."""


def press(at, label):
    """Press a button (or form button) by its label."""
    next(b for b in at.button if b.label == label).click().run()


def name_box(at):
    """The 'Nombre' box of the 'Nueva categoría' form."""
    return next(t for t in at.text_input if t.label == "Nombre")

def description_box(at):
    """The 'Descripción' box of the 'Nueva categoría' form."""
    return next(t for t in at.text_input if t.label == "Descripción")

def test_loads_without_errors(open_page):
    at = open_page("7_categories.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Categorías"


def test_creates_a_category(open_page, data, text_of):
    at = open_page("7_categories.py").run()
    name_box(at).set_value("Mascotas")
    description_box(at).set_value("Perros y gatos")
    press(at, "Crear categoría")
    assert "creada" in text_of(at.success)
    assert "mascotas" in data.all_categories()                     # the name is saved in lowercase                   # the name is saved in lowercase


def test_rejects_an_empty_name(open_page, text_of):
    at = open_page("7_categories.py").run()
    name_box(at).set_value("  ")
    press(at, "Crear categoría")
    assert "El nombre no puede estar vac" in text_of(at.error)


def test_rejects_a_name_that_already_exists(open_page, data, text_of):
    at = open_page("7_categories.py").run()
    name_box(at).set_value("necesidad")
    press(at, "Crear categoría")
    assert "No se creó" in text_of(at.error)


def test_deletes_a_category_at_zero_percent(open_page, data, text_of):
    data.create_category("mascotas", "Perros y gatos")
    at = open_page("7_categories.py").run()
    at.button(key="del_mascotas").click().run()
    assert "eliminada" in text_of(at.success)
    assert "mascotas" not in data.all_categories()


def test_a_category_with_percentage_cannot_be_deleted_from_the_page(open_page):
    at = open_page("7_categories.py").run()
    assert not [b for b in at.button if b.key == "del_deseo"]      # deseo has 30%: no delete button


def test_the_protected_category_has_no_buttons(open_page):
    at = open_page("7_categories.py").run()
    assert not [b for b in at.button if b.key in ("ren_ahorro", "del_ahorro")]


def test_renames_a_category(open_page, data, text_of):
    at = open_page("7_categories.py").run()
    at.button(key="ren_deseo").click().run()
    at.text_input(key="rn_deseo").set_value("gustos")
    at.button(key="rn_ok").click().run()
    assert "ahora se llama" in text_of(at.success)
    assert "gustos" in data.all_categories()
    assert "deseo" not in data.all_categories()


def test_rename_rejects_an_empty_name(open_page, data, text_of):
    at = open_page("7_categories.py").run()
    at.button(key="ren_deseo").click().run()
    at.text_input(key="rn_deseo").set_value("  ")
    at.button(key="rn_ok").click().run()
    assert "no puede estar vac" in text_of(at.error)
    assert "deseo" in data.all_categories()


def test_rename_can_be_cancelled(open_page, data):
    at = open_page("7_categories.py").run()
    at.button(key="ren_deseo").click().run()
    at.button(key="rn_cancel").click().run()
    assert at.session_state["renaming"] is None
    assert "deseo" in data.all_categories()


def test_changes_the_percentages(open_page, data, text_of):
    at = open_page("7_categories.py").run()
    at.number_input(key="pct_necesidad_0").set_value(40.0)
    at.number_input(key="pct_deseo_0").set_value(40.0).run()
    assert not at.button(key="pct_save").disabled                  # 40 + 40 + 20 = 100
    at.button(key="pct_save").click().run()
    assert "Porcentajes guardados" in text_of(at.success)
    goals = data.category_goals()
    assert goals["necesidad"] == 40 and goals["deseo"] == 40


def test_save_is_disabled_if_the_total_is_not_100(open_page):
    at = open_page("7_categories.py").run()
    at.number_input(key="pct_necesidad_0").set_value(60.0).run()   # 60 + 30 + 20 = 110
    assert at.button(key="pct_save").disabled


def test_save_is_disabled_if_only_one_category_changes(open_page):
    at = open_page("7_categories.py").run()
    at.number_input(key="pct_necesidad_0").set_value(50.0).run()   # nothing changed
    assert at.button(key="pct_save").disabled

def test_rejects_an_empty_description(open_page, data, text_of):
    at = open_page("7_categories.py").run()
    name_box(at).set_value("Mascotas")
    press(at, "Crear categoría")
    assert "La descripción no puede estar vac" in text_of(at.error)
    assert "mascotas" not in data.all_categories()