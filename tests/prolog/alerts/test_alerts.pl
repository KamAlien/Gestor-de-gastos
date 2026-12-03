:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/alerts/alerts').      % ajusta la ruta
:- ensure_loaded('../../helpers_alerts').

:- begin_tests(alerts).

test(errores_primero, [setup((al_fixture, al_income(500), al_expense(700, necesidad), al_expense(10, pendiente))), cleanup(al_clean)]) :-
    alerts(2026, 11, [alert(Primero, _, _)|_]),
    assertion(Primero == error).

test(junta_avisos_de_varios_archivos, [setup((al_fixture, al_expense(10, pendiente))), cleanup(al_clean)]) :-
    alerts(2026, 11, L),
    findall(C, member(alert(_, C, _), L), Codes),
    assertion(memberchk(no_income, Codes)),      % viene de income_alerts
    assertion(memberchk(pending, Codes)).        % viene de expenses_alerts

test(otro_mes_no_se_mezcla, [setup((al_fixture, al_income(500), al_expense(700, necesidad))), cleanup(al_clean)]) :-
    alerts(2026, 10, L),
    assertion(L == []).

:- end_tests(alerts).
