:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/operations/classification_rules').   % carga tambien la validacion y la persistencia
:- ensure_loaded('../../helpers_learned_rules').

:- begin_tests(valid_learned_rule).

test(palabra_nueva_y_categoria_valida, [setup(lr_fixture), cleanup(lr_clean)]):-
    valid_learned_rule("aguacate", necesidad, 2026, 12, 3).

test(acepta_atomo_y_mayusculas_o_tildes, [setup(lr_fixture), cleanup(lr_clean)]):-
    valid_learned_rule('Te', deseo, 2026, 12, 3),
    valid_learned_rule("Guayaba", necesidad, 2026, 12, 3).

test(rechaza_una_frase, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule("aguacate hass", necesidad, 2026, 12, 3).

test(rechaza_texto_vacio, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule("", necesidad, 2026, 12, 3).

test(rechaza_una_sola_letra, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule("a", necesidad, 2026, 12, 3).

test(rechaza_no_texto, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule(123, necesidad, 2026, 12, 3).

test(rechaza_categoria_que_no_existe, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule("aguacate", viajes, 2026, 12, 3).

test(rechaza_ahorro_y_pendiente, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    ( valid_learned_rule("aguacate", ahorro, 2026, 12, 3)
    ; valid_learned_rule("aguacate", pendiente, 2026, 12, 3) ).

test(rechaza_palabra_que_ya_tiene_regla_del_sistema, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule("pan", deseo, 2026, 12, 3).      % "pan" ya es necesidad en la configuracion

test(rechaza_palabra_con_regla_aunque_cambie_el_plural_o_la_tilde, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    valid_learned_rule("PAN", necesidad, 2026, 12, 3).

test(rechaza_palabra_ya_aprendida, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    lr_learn("aguacate", necesidad),
    valid_learned_rule("aguacate", necesidad, 2026, 12, 4).

test(rechaza_fecha_invalida, [setup(lr_fixture), cleanup(lr_clean), fail]):-
    ( valid_learned_rule("aguacate", necesidad, 2026, 13, 3)
    ; valid_learned_rule("aguacate", necesidad, 2026, 12, 32)
    ; valid_learned_rule("aguacate", necesidad, 1999, 12, 3)
    ; valid_learned_rule("aguacate", necesidad, 2026, 12, x) ).

:- end_tests(valid_learned_rule).
