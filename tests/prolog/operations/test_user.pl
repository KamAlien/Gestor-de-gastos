:- encoding(utf8).
%=================================================================================================================================================
% TESTS DE LAS OPERACIONES DEL USUARIO (prolog/operations/user.pl)
% Correr desde la carpeta del proyecto:
%   swipl -g run_tests -t halt tests/prolog/operations/test_user.pl
% Antes de cada prueba: el usuario y los archivos de data/ se redirigen a temporales
% (no se toca data/) y al terminar se deja todo como estaba.
%=================================================================================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/operations/user').
:- ensure_loaded('../../helpers_persistence').     % isolate_data_files/0

% ---- ayudas (fuera de las pruebas) ----
:- dynamic tu_user_backup/1, tu_file_backup/1, tu_table_backup/1.

tu_setup :-
    isolate_data_files,
    retractall(tu_user_backup(_)),
    forall(user(N, A, E), assertz(tu_user_backup(user(N, A, E)))),
    retractall(user(_, _, _)),
    % se guarda una copia de ingresos y gastos para devolverlos tal cual al terminar
    retractall(tu_table_backup(_)),
    forall(incomes(A1, B1, C1, D1, E1, F1), assertz(tu_table_backup(incomes(A1, B1, C1, D1, E1, F1)))),
    forall(expenses(A2, B2, C2, D2, E2, F2, G2), assertz(tu_table_backup(expenses(A2, B2, C2, D2, E2, F2, G2)))),
    retractall(incomes(_, _, _, _, _, _)),
    retractall(expenses(_, _, _, _, _, _, _)),
    user_file(F0), assertz(tu_file_backup(F0)),
    tmp_file(tu_user, T),
    retractall(user_file(_)), assertz(user_file(T)).

tu_cleanup :-
    user_file(T), ( exists_file(T) -> delete_file(T) ; true ),
    retractall(user_file(_)),
    forall(retract(tu_file_backup(F0)), assertz(user_file(F0))),
    retractall(user(_, _, _)),
    forall(retract(tu_user_backup(U)), assertz(U)),
    retractall(incomes(_, _, _, _, _, _)),
    retractall(expenses(_, _, _, _, _, _, _)),
    forall(retract(tu_table_backup(T0)), assertz(T0)).

tu_saved_users(Users) :-
    user_file(F),
    ( exists_file(F)
    -> setup_call_cleanup(open(F, read, S, [encoding(utf8)]), read_terms(S, Users), close(S))
    ;  Users = [] ).

%--------------------------------------------------------------------------
% create_user/3 y update_user/3
%--------------------------------------------------------------------------
:- begin_tests(user_create_update).

test(create_valid_user, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    user("Kam", 20, "k@x.com").

test(create_saves_to_file, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    tu_saved_users(Us),
    Us == [user("Kam", 20, "k@x.com")].

test(create_rejects_second_user, [fail, setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    create_user("Ana", 30, "a@x.com").

test(second_user_leaves_first_untouched, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    \+ create_user("Ana", 30, "a@x.com"),
    findall(N, user(N, _, _), L),
    L == ["Kam"].

test(create_rejects_empty_name, [fail, setup(tu_setup), cleanup(tu_cleanup)])  :- create_user("", 20, "k@x.com").
test(create_rejects_age_zero, [fail, setup(tu_setup), cleanup(tu_cleanup)])    :- create_user("Kam", 0, "k@x.com").
test(create_rejects_age_string, [fail, setup(tu_setup), cleanup(tu_cleanup)])  :- create_user("Kam", "20", "k@x.com").

test(invalid_create_leaves_nothing, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    \+ create_user("", 20, "k@x.com"),
    \+ user(_, _, _),
    tu_saved_users(Us),
    Us == [].

test(update_changes_the_data, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    update_user("Kam", 21, "nuevo@x.com"),
    findall(N-A-E, user(N, A, E), L),
    L == ["Kam"-21-"nuevo@x.com"].

test(update_saves_to_file, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    update_user("Kamila", 21, "nuevo@x.com"),
    tu_saved_users(Us),
    Us == [user("Kamila", 21, "nuevo@x.com")].

test(update_without_user_fails, [fail, setup(tu_setup), cleanup(tu_cleanup)]) :-
    update_user("Kam", 20, "k@x.com").

test(invalid_update_keeps_old_data, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    create_user("Kam", 20, "k@x.com"),
    \+ update_user("Kam", -5, "k@x.com"),
    user("Kam", 20, "k@x.com").

test(cant_user_counts, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    cant_user(0),
    create_user("Kam", 20, "k@x.com"),
    cant_user(1).

:- end_tests(user_create_update).

%--------------------------------------------------------------------------
% ingresos y gastos: user.pl solo reenvia a create_/delete_ ; se comprueba el resultado
%--------------------------------------------------------------------------
:- begin_tests(user_registers).

test(register_income, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    register_incomes(2026, 3, 1, "Sueldo", 1700, salario),
    incomes(2026, 3, 1, "Sueldo", 1700, salario).

test(register_income_rejects_unknown_type, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    \+ register_incomes(2026, 3, 1, "Sueldo", 1700, regalo),
    \+ incomes(2026, 3, 1, "Sueldo", 1700, _).

test(register_income_rejects_bad_date, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    \+ register_incomes(2026, 2, 30, "Sueldo", 1700, salario),
    \+ incomes(2026, 2, 30, _, _, _).

test(delete_income, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    register_incomes(2026, 3, 1, "Sueldo", 1700, salario),
    delete_income(2026, 3, 1, "Sueldo", 1700, salario),
    \+ incomes(2026, 3, 1, "Sueldo", 1700, salario).

test(register_expense_uses_seven_fields, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    register_expenses(2026, 3, 2, "Super mercado", 200, necesidad, "Mercado"),
    expenses(2026, 3, 2, "Super mercado", 200, necesidad, "Mercado").

test(register_expense_rejects_unknown_category, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    \+ register_expenses(2026, 3, 2, "Algo", 50, inventada, "Algo"),
    \+ expenses(2026, 3, 2, "Algo", 50, _, _).

test(register_expense_rejects_negative_amount, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    \+ register_expenses(2026, 3, 2, "Algo", -5, necesidad, "Algo").

test(register_expense_rejects_empty_description, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    \+ register_expenses(2026, 3, 2, "", 50, necesidad, "Algo").

test(delete_expense, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    register_expenses(2026, 3, 2, "Super mercado", 200, necesidad, "Mercado"),
    delete_expenses(2026, 3, 2, "Super mercado", 200, necesidad, "Mercado"),
    \+ expenses(2026, 3, 2, "Super mercado", 200, _, _).

test(delete_expense_that_does_not_exist, [fail, setup(tu_setup), cleanup(tu_cleanup)]) :-
    delete_expenses(2026, 3, 2, "Fantasma", 1, necesidad, "Fantasma").

test(suggest_category_returns_an_atom, [setup(tu_setup), cleanup(tu_cleanup)]) :-
    suggest_category("Cena", "Restaurante", C),
    atom(C).

:- end_tests(user_registers).
