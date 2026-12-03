:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/alerts/income_alerts').      % ajusta la ruta
:- ensure_loaded('../../helpers_alerts').

:- begin_tests(income_alerts).

test(gastos_sin_ingresos, [setup((al_fixture, al_expense(100, necesidad))), cleanup(al_clean)]) :-
    once(alert(2026, 11, warn, no_income, _)).

test(con_ingresos_no_avisa, [setup((al_fixture, al_income(500), al_expense(100, necesidad))), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, no_income, _).

test(mes_vacio_no_avisa, [setup(al_fixture), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, no_income, _).

:- end_tests(income_alerts).
