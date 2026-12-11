:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/operations/persistence/persistence_learned_rules').
:- ensure_loaded('../../helpers_learned_rules').

lp_temp(File):-
    tmp_file(learned_rules_test, Path),
    atom_concat(Path, '.pl', File).
lp_add(Word, Category, Y, M, D):-
    assertz(learned_rule(Word, Category, Y, M, D)),
    assertz(text_rule(Word, Category)).

:- begin_tests(persistence_learned_rules).

test(guardar_y_cargar_recupera_las_reglas, [setup(lr_fixture), cleanup(lr_clean)]):-
    lp_temp(File),
    lp_add("aguacate", necesidad, 2026, 12, 3),
    lp_add("guayaba", deseo, 2026, 12, 4),
    save_learned_rules(File),
    lr_clean,
    \+ learned_rule(_, _, _, _, _),
    load_learned_rules(File),
    learned_rule("aguacate", necesidad, 2026, 12, 3),
    learned_rule("guayaba", deseo, 2026, 12, 4),
    delete_file(File).

test(cargar_tambien_activa_el_text_rule, [setup(lr_fixture), cleanup(lr_clean)]):-
    lp_temp(File),
    lp_add("aguacate", necesidad, 2026, 12, 3),
    save_learned_rules(File),
    lr_clean,
    \+ text_rule("aguacate", _),
    load_learned_rules(File),
    text_rule("aguacate", necesidad),
    delete_file(File).

test(cargar_dos_veces_no_duplica, [setup(lr_fixture), cleanup(lr_clean)]):-
    lp_temp(File),
    lp_add("aguacate", necesidad, 2026, 12, 3),
    save_learned_rules(File),
    load_learned_rules(File),
    load_learned_rules(File),
    findall(x, learned_rule("aguacate", necesidad, _, _, _), L1),
    findall(x, text_rule("aguacate", necesidad), L2),
    assertion(L1 == [x]),
    assertion(L2 == [x]),
    delete_file(File).

test(cargar_no_toca_las_reglas_del_sistema, [setup(lr_fixture), cleanup(lr_clean)]):-
    lp_temp(File),
    save_learned_rules(File),          % archivo vacio
    load_learned_rules(File),
    text_rule("pan", necesidad),
    delete_file(File).

test(si_no_hay_archivo_no_cambia_nada, [setup(lr_fixture), cleanup(lr_clean)]):-
    lp_temp(File),
    \+ exists_file(File),
    lp_add("aguacate", necesidad, 2026, 12, 3),
    load_learned_rules(File),
    learned_rule("aguacate", necesidad, 2026, 12, 3).

test(guarda_y_carga_una_palabra_sin_tilde, [setup(lr_fixture), cleanup(lr_clean)]):-
    lp_temp(File),
    lp_add("pina", necesidad, 2026, 12, 3),
    save_learned_rules(File),
    lr_clean,
    load_learned_rules(File),
    learned_rule("pina", necesidad, 2026, 12, 3),
    delete_file(File).

:- end_tests(persistence_learned_rules).
