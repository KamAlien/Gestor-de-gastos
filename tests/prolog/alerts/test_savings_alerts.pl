:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/alerts/expenses_alerts').       % ajusta la ruta
:- ensure_loaded('../../helpers_alerts').

:- begin_tests(savings_alerts).

test(poco_ahorro, [setup((al_fixture, al_income(1000), al_expense(450, necesidad), al_expense(400, deseo))), cleanup(al_clean)]) :-
    % ahorró 15% < 20%
    once(alert(2026, 11, warn, low_savings, Msg)),
    assertion(sub_string(Msg, _, _, _, "15%")).

test(ahorro_en_su_meta_no_avisa, [setup((al_fixture, al_income(1000), al_expense(800, necesidad))), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, low_savings, _).

test(sin_ingresos_no_avisa, [setup((al_fixture, al_expense(100, necesidad))), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, low_savings, _).

% PENDIENTE: tests de negative_account (necesitan armar una cuenta con saldo negativo con tus predicados reales).

:- end_tests(savings_alerts).
