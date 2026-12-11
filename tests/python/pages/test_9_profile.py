"""Tests of app/pages/9_profile.py (Profile page)."""


def press(at, label):
    """Press a button (or form button) by its label."""
    next(b for b in at.button if b.label == label).click().run()


def test_loads_without_errors(open_page):
    at = open_page("9_profile.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Perfil y datos"


def test_shows_the_saved_user(open_page, data):
    data.save_user("Ana Perez", 30, "ana@correo.com")
    at = open_page("9_profile.py").run()
    assert at.text_input(key="pf_name").value == "Ana Perez"
    assert at.number_input(key="pf_age").value == 30
    assert at.text_input(key="pf_email").value == "ana@correo.com"


def test_saves_the_profile(open_page, data, text_of):
    at = open_page("9_profile.py").run()
    at.text_input(key="pf_name").set_value("Kam")
    at.number_input(key="pf_age").set_value(20)
    at.text_input(key="pf_email").set_value("kam@correo.com")
    press(at, "Guardar perfil")
    assert "Perfil guardado" in text_of(at.success)
    assert data.get_user() == ("Kam", 20, "kam@correo.com")


def test_updates_an_existing_profile(open_page, data):
    data.save_user("Ana Perez", 30, "ana@correo.com")
    at = open_page("9_profile.py").run()
    at.text_input(key="pf_name").set_value("Ana Gomez")
    press(at, "Guardar perfil")
    assert data.get_user()[0] == "Ana Gomez"


def test_rejects_an_empty_name(open_page, data, text_of):
    at = open_page("9_profile.py").run()
    at.text_input(key="pf_name").set_value("   ")
    press(at, "Guardar perfil")
    assert "El nombre no puede estar vac" in text_of(at.error)
    assert data.get_user() is None


def test_save_everything_button(open_page, text_of):
    at = open_page("9_profile.py").run()
    at.button(key="pf_save_all").click().run()
    assert "Todo guardado" in text_of(at.success)
