:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/alerts/expenses_alerts').      % ajusta la ruta
:- ensure_loaded('../../helpers_alerts').

:- begin_tests(expenses_alerts).

test(mes_sano_sin_avisos, [setup((al_fixture, al_income(1000), al_expense(450, necesidad), al_expense(250, deseo))), cleanup(al_clean)]) :-
    findall(C, alert(2026, 11, _, C, _), Codes),
    Codes \= [_|_].     % ningún aviso de gastos (necesidad 45%, deseo 25%)

test(deficit, [setup((al_fixture, al_income(500), al_expense(700, necesidad))), cleanup(al_clean)]) :-
    once(alert(2026, 11, error, deficit, Msg)),
    assertion(sub_string(Msg, _, _, _, "$200")).

test(sin_deficit_si_gastas_igual, [setup((al_fixture, al_income(500), al_expense(500, necesidad))), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, deficit, _).

test(categoria_pasada_de_su_meta, [setup((al_fixture, al_income(1000), al_expense(600, necesidad))), cleanup(al_clean)]) :-
    once(alert(2026, 11, warn, over_budget(necesidad), Msg)),
    assertion(sub_string(Msg, _, _, _, "60%")),
    assertion(sub_string(Msg, _, _, _, "meta es 50%")).

test(categoria_en_su_meta_no_avisa, [setup((al_fixture, al_income(1000), al_expense(500, necesidad))), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, over_budget(necesidad), _).

test(ahorro_y_pendiente_no_cuentan, [setup((al_fixture, al_income(1000), al_expense(900, pendiente))), cleanup(al_clean)]) :-
    \+ alert(2026, 11, _, over_budget(ahorro), _),
    \+ alert(2026, 11, _, over_budget(pendiente), _).

test(categoria_creada_por_el_usuario, [setup((al_fixture, al_category(mascotas, "Mascotas", 5), al_income(1000), al_expense(100, mascotas))), cleanup(al_clean)]) :-
    once(alert(2026, 11, warn, over_budget(mascotas), _)).

test(un_gasto_pendiente, [setup((al_fixture, al_income(1000), al_expense(10, pendiente))), cleanup(al_clean)]) :-
    once(alert(2026, 11, warn, pending, Msg)),
    assertion(Msg == "1 gasto no se pudo clasificar solo.").

test(varios_gastos_pendientes, [setup((al_fixture, al_income(1000), al_expense(10, pendiente), al_expense(20, pendiente))), cleanup(al_clean)]) :-
    once(alert(2026, 11, warn, pending, Msg)),
    assertion(sub_string(Msg, 0, _, _, "2 gastos")).

:- end_tests(expenses_alerts).
