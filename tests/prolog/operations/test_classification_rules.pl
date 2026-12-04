:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/operations/classification').         % classify_expense/3 y rename_category_in_rules/2
:- ensure_loaded('../../../prolog/operations/classification_rules').
:- ensure_loaded('../../helpers_learned_rules').

% lr_fixture ya manda los guardados a un archivo temporal (ver helpers_learned_rules.pl)
lr_setup:- lr_fixture.
lr_cleanup:- lr_clean.

:- begin_tests(classification_rules).

test(aprender_guarda_la_regla_con_su_fecha, [setup(lr_setup), cleanup(lr_cleanup)]):-
    create_learned_rule("Aguacate", necesidad, 2026, 12, 3),
    learned_rule("aguacate", necesidad, 2026, 12, 3),
    text_rule("aguacate", necesidad).

test(aprender_rechaza_una_palabra_que_ya_tiene_regla, [setup(lr_setup), cleanup(lr_cleanup), fail]):-
    create_learned_rule("pan", deseo, 2026, 12, 3).

test(aprender_rechazado_no_cambia_nada, [setup(lr_setup), cleanup(lr_cleanup)]):-
    findall(W, learned_rule(W, _, _, _, _), Before),
    \+ create_learned_rule("aguacate hass", necesidad, 2026, 12, 3),
    \+ create_learned_rule("aguacate", viajes, 2026, 12, 3),
    findall(W, learned_rule(W, _, _, _, _), After),
    assertion(Before == After).

test(el_clasificador_ya_usa_la_regla, [setup(lr_setup), cleanup(lr_cleanup)]):-
    classify_expense("Aguacate", "", Before),
    assertion(Before == pendiente),
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    classify_expense("Compre aguacates hass", "", After),
    assertion(After == necesidad).

test(olvidar_borra_la_regla_y_vuelve_a_preguntar, [setup(lr_setup), cleanup(lr_cleanup)]):-
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    delete_learned_rule("aguacate", necesidad),
    \+ learned_rule("aguacate", _, _, _, _),
    \+ text_rule("aguacate", _),
    classify_expense("aguacate", "", Category),
    assertion(Category == pendiente).

test(no_se_puede_olvidar_una_regla_del_sistema, [setup(lr_setup), cleanup(lr_cleanup), fail]):-
    delete_learned_rule("pan", necesidad).

test(no_se_puede_olvidar_con_otra_categoria, [setup(lr_setup), cleanup(lr_cleanup), fail]):-
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    delete_learned_rule("aguacate", deseo).

test(olvidar_no_borra_las_demas, [setup(lr_setup), cleanup(lr_cleanup)]):-
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    create_learned_rule("guayaba", necesidad, 2026, 12, 4),
    delete_learned_rule("aguacate", necesidad),
    learned_rule("guayaba", necesidad, 2026, 12, 4),
    text_rule("guayaba", necesidad).

test(origen_aprendida_y_base, [setup(lr_setup), cleanup(lr_cleanup)]):-
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    once(classification_rule("aguacate", necesidad, Origin)),
    assertion(Origin == learned(2026, 12, 3)),
    once(classification_rule("pan", necesidad, Base)),
    assertion(Base == base),
    \+ classification_rule("aguacate", necesidad, base).

test(renombrar_categoria_mueve_las_aprendidas, [setup(lr_setup), cleanup(lr_cleanup)]):-
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    rename_category_in_rules(necesidad, esencial),
    rename_category_in_learned_rules(necesidad, esencial),
    learned_rule("aguacate", esencial, 2026, 12, 3),
    text_rule("aguacate", esencial),
    \+ learned_rule(_, necesidad, _, _, _),
    % dejar la configuracion como estaba
    rename_category_in_rules(esencial, necesidad),
    rename_category_in_learned_rules(esencial, necesidad).

test(aprender_guarda_en_el_archivo, [setup(lr_setup), cleanup(lr_cleanup)]):-
    create_learned_rule("aguacate", necesidad, 2026, 12, 3),
    learned_rules_file(File),
    exists_file(File),
    read_file_to_terms(File, Terms, []),
    assertion(Terms == [learned_rule("aguacate", necesidad, 2026, 12, 3)]).

:- end_tests(classification_rules).
