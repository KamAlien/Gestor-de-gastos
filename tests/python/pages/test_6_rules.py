"""Tests of app/pages/6_rules.py (Rules page)."""
import datetime as dt


def press(at, label):
    """Press a button (or form button) by its label."""
    next(b for b in at.button if b.label == label).click().run()


def new_rule_category(at):
    """The category selector of the 'Nueva regla' form (the other 'Categoría' one is the filter)."""
    return next(s for s in at.selectbox if s.label == "Categoría" and s.key != "r_cat")


def new_rule_word(at):
    """The word box of the 'Nueva regla' form."""
    return next(t for t in at.text_input if t.label == "Palabra")


def words(data):
    """Words of every rule the classifier has."""
    return [r["word"] for r in data.classifier_rules()]


def test_loads_without_errors(open_page):
    at = open_page("6_rules.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Reglas"


def test_creates_a_rule(open_page, data, text_of):
    at = open_page("6_rules.py").run()
    new_rule_word(at).set_value("tamal")
    new_rule_category(at).select("deseo")
    press(at, "Guardar regla")
    assert "Aprendí" in text_of(at.success)
    assert "tamal" in words(data)


def test_rejects_more_than_one_word(open_page, data, text_of):
    at = open_page("6_rules.py").run()
    new_rule_word(at).set_value("dos palabras")
    press(at, "Guardar regla")
    assert "una sola palabra" in text_of(at.error)
    assert "dos palabras" not in words(data)


def test_rejects_an_empty_word(open_page, text_of):
    at = open_page("6_rules.py").run()
    new_rule_word(at).set_value("   ")
    press(at, "Guardar regla")
    assert "una sola palabra" in text_of(at.error)


def test_rejects_a_repeated_word(open_page, data, text_of):
    data.learn_rule("tamal", "deseo", 2026, 12, 5)
    at = open_page("6_rules.py").run()
    new_rule_word(at).set_value("tamal")
    press(at, "Guardar regla")
    assert "Ya existe una regla" in text_of(at.error)
    assert words(data).count("tamal") == 1


def test_forgets_a_learned_rule(open_page, data, text_of):
    data.learn_rule("quokka", "deseo", 2026, 12, 5)
    at = open_page("6_rules.py").run()
    at.button(key="forget_quokka_deseo").click().run()
    assert "Olvidé la regla" in text_of(at.success)
    assert not any(r["word"] == "quokka" for r in data.classifier_rules())


def test_base_rules_cannot_be_forgotten(open_page, data):
    at = open_page("6_rules.py").run()
    assert not [b for b in at.button if b.label == "Olvidar"]       # no learned rules: no forget buttons


def test_the_origin_filter_only_shows_learned_rules(open_page, data, text_of):
    data.learn_rule("quokka", "deseo", 2026, 12, 5)
    at = open_page("6_rules.py").run()
    at.selectbox(key="r_origin").select("aprendida").run()
    assert "Mostrando 1 de 1" in text_of(at.markdown)


def test_the_word_filter_narrows_the_list(open_page, data, text_of):
    data.learn_rule("tamal", "deseo", 2026, 12, 5)
    at = open_page("6_rules.py").run()
    at.text_input(key="r_search").set_value("tamal").run()
    assert "Mostrando 1 de 1" in text_of(at.markdown)


def test_try_the_classifier_with_a_pending_expense(open_page, text_of):
    at = open_page("6_rules.py").run()
    at.text_input(key="t_desc").set_value("zzzxqw")
    at.button(key="t_try").click().run()
    assert "pendiente" in text_of(at.markdown)


def test_try_the_classifier_with_a_learned_rule(open_page, data, text_of):
    data.learn_rule("tamal", "deseo", 2026, 12, 5)
    at = open_page("6_rules.py").run()
    at.text_input(key="t_desc").set_value("Compré un tamal")
    at.button(key="t_try").click().run()
    assert "Le pondría" in text_of(at.markdown)
    assert "deseo" in text_of(at.markdown)


def test_try_the_classifier_needs_a_description(open_page, text_of):
    at = open_page("6_rules.py").run()
    at.button(key="t_try").click().run()
    assert "Escribe la descripción" in text_of(at.markdown)

def test_debug_rules(data):
    print("learn_rule devolvio:", data.learn_rule("tamal", "deseo", 2026, 12, 5))
    rules = data.classifier_rules()
    print("total reglas:", len(rules))
    print("aprendidas:", [r for r in rules if r["origin"] == "learned"])
    print("primeras 3:", rules[:3])
    print("tamal:", [r for r in rules if r["word"] == "tamal"])