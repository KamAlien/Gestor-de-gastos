:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/rules/valid_savings_plan').

% Ayudas FUERA de begin_tests: assertz/retractall dentro de un test crearian hechos locales del modulo.
% El test deja sus propias categorias y, al terminar, devuelve las que habia antes.
:- dynamic vp_saved/3.

vp_fixture:-
    retractall(vp_saved(_, _, _)),
    forall(categories(N, D, P), assertz(vp_saved(N, D, P))),
    retractall(categories(_, _, _)),
    assertz(categories(necesidad, "Gastos basicos", 50)),
    assertz(categories(deseo, "Gustos", 30)),
    assertz(categories(ahorro, "Ahorro", 20)),
    assertz(categories(pendiente, "Sin clasificar", 0)).

vp_clean:-
    retractall(categories(_, _, _)),
    forall(vp_saved(N, D, P), assertz(categories(N, D, P))),
    retractall(vp_saved(_, _, _)).

:- begin_tests(valid_savings_plan).

% ------------------------------------------------------------------ la meta
test(meta_entera_positiva):-
    valid_plan_goal(1000).

test(meta_con_decimales):-
    valid_plan_goal(250.5).

test(rechaza_meta_cero, [fail]):-
    valid_plan_goal(0).

test(rechaza_meta_negativa, [fail]):-
    valid_plan_goal(-100).

test(rechaza_meta_que_es_texto, [fail]):-
    valid_plan_goal("1000").

% ------------------------------------------------------------------ los meses
test(acepta_un_mes):-
    valid_plan_months(1).

test(acepta_cincuenta_anios):-
    valid_plan_months(600).

test(rechaza_cero_meses, [fail]):-
    valid_plan_months(0).

test(rechaza_mas_de_cincuenta_anios, [fail]):-
    valid_plan_months(601).

test(rechaza_meses_con_decimales, [fail]):-
    valid_plan_months(3.5).

test(rechaza_meses_que_son_texto, [fail]):-
    valid_plan_months(tres).

% ------------------------------------------------------------------ la duracion en anios y meses
test(acepta_solo_anios):-
    valid_plan_duration(2, 0).

test(acepta_solo_meses):-
    valid_plan_duration(0, 6).

test(acepta_anios_y_meses):-
    valid_plan_duration(1, 3).

test(rechaza_duracion_cero, [fail]):-
    valid_plan_duration(0, 0).

test(rechaza_anios_negativos, [fail]):-
    valid_plan_duration(-1, 5).

test(rechaza_meses_negativos, [fail]):-
    valid_plan_duration(1, -5).

test(rechaza_anios_con_decimales, [fail]):-
    valid_plan_duration(1.5, 0).

test(rechaza_duracion_que_no_es_numero, [fail]):-
    valid_plan_duration(uno, 2).

% ------------------------------------------------------------------ las prioridades
test(acepta_una_categoria, [setup(vp_fixture), cleanup(vp_clean)]):-
    valid_plan_priorities([deseo-50]).

test(acepta_varias_en_orden, [setup(vp_fixture), cleanup(vp_clean)]):-
    valid_plan_priorities([deseo-50, necesidad-10]).

test(acepta_los_extremos_0_y_100, [setup(vp_fixture), cleanup(vp_clean)]):-
    valid_plan_priorities([deseo-100, necesidad-0]).

test(rechaza_lista_vacia, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([]).

test(rechaza_lo_que_no_es_lista, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities(deseo-50).

test(rechaza_categoria_repetida, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([deseo-50, deseo-20]).

test(rechaza_categoria_que_no_existe, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([viajes-50]).

test(rechaza_recortar_el_ahorro, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([ahorro-50]).

test(rechaza_recortar_pendiente, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([pendiente-50]).

test(rechaza_porcentaje_mayor_a_100, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([deseo-150]).

test(rechaza_porcentaje_negativo, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([deseo-(-5)]).

test(rechaza_porcentaje_que_no_es_numero, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([deseo-mucho]).

test(rechaza_categoria_escrita_como_texto, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities(["deseo"-50]).

test(rechaza_un_elemento_que_no_es_pareja, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_plan_priorities([deseo]).

% ------------------------------------------------------------------ el plan completo
test(acepta_un_plan_correcto, [setup(vp_fixture), cleanup(vp_clean)]):-
    valid_savings_plan(1000, 3, [deseo-50, necesidad-10]).

test(rechaza_el_plan_si_falla_la_meta, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_savings_plan(0, 3, [deseo-50]).

test(rechaza_el_plan_si_fallan_los_meses, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_savings_plan(1000, 0, [deseo-50]).

test(rechaza_el_plan_si_fallan_las_prioridades, [setup(vp_fixture), cleanup(vp_clean), fail]):-
    valid_savings_plan(1000, 3, [ahorro-50]).

:- end_tests(valid_savings_plan).