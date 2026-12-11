:- encoding(utf8).
%=================================================================================================================
% TESTS DE LOS TIPOS PERMITIDOS (prolog/types/types_categories.pl)
% Correr desde la carpeta del proyecto:
%   swipl -g run_tests -t halt tests/prolog/types/test_types_categories.pl
% expenses_type/1 se DEDUCE de categories/3; income_type/1 y saving_account_type/1 son listas fijas.
% Antes de cada prueba se guarda una copia de categories/3 y al terminar se devuelve tal cual.
%=================================================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/datos').
:- ensure_loaded('../../../prolog/types/types_categories').

% ---- ayudas (fuera de las pruebas) ----
:- dynamic tc_backup/1.

% Guarda las categorias que haya y deja las 3 por defecto de datos.pl, para que cada prueba
% parta siempre del mismo estado aunque otros archivos de pruebas hayan tocado categories/3.
tc_setup :-
    retractall(tc_backup(_)),
    forall(categories(C, D, P), assertz(tc_backup(categories(C, D, P)))),
    retractall(categories(_, _, _)),
    assertz(categories(necesidad, "Gastos obligatorios", 50)),
    assertz(categories(deseo, "Gastos discrecionales", 30)),
    assertz(categories(ahorro, "Ahorro del mes", 20)).

tc_cleanup :-
    retractall(categories(_, _, _)),
    forall(retract(tc_backup(F)), assertz(F)).

tc_expense_types(Types) :-
    findall(C, expenses_type(C), Types).

% Los cambios a categories/3 se hacen aqui (fuera de las pruebas): dentro de una prueba, assertz y
% retractall actuarian sobre el modulo de la prueba y no sobre las categorias reales.
tc_add_category(Name) :-
    assertz(categories(Name, "Categoria de prueba", 0)).

tc_remove_category(Name) :-
    retractall(categories(Name, _, _)).

%--------------------------------------------------------------------------
% expenses_type/1: las categorias donde se puede poner un gasto
%--------------------------------------------------------------------------
:- begin_tests(types_expenses).

test(includes_the_normal_categories, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    tc_expense_types(Types),
    memberchk(necesidad, Types),
    memberchk(deseo, Types).

test(excludes_ahorro, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    \+ expenses_type(ahorro).

test(excludes_pendiente, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    \+ expenses_type(pendiente).

test(exactly_the_default_ones, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    tc_expense_types(Types),
    msort(Types, Sorted),
    Sorted == [deseo, necesidad].

test(rejects_a_category_that_does_not_exist, [fail, setup(tc_setup), cleanup(tc_cleanup)]) :-
    expenses_type(inventada).

test(a_new_category_becomes_an_expense_type, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    tc_add_category(mascotas),
    expenses_type(mascotas).

test(a_deleted_category_stops_being_an_expense_type, [fail, setup(tc_setup), cleanup(tc_cleanup)]) :-
    tc_remove_category(deseo),
    expenses_type(deseo).

test(with_only_ahorro_and_pendiente_there_are_none, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    tc_remove_category(necesidad),
    tc_remove_category(deseo),
    tc_expense_types(Types),
    Types == [].

test(checking_does_not_leave_choicepoints_or_change_data, [setup(tc_setup), cleanup(tc_cleanup)]) :-
    findall(C-D-P, categories(C, D, P), Before),
    tc_expense_types(_),
    findall(C-D-P, categories(C, D, P), After),
    Before == After.

:- end_tests(types_expenses).

%--------------------------------------------------------------------------
% income_type/1: lista fija
%--------------------------------------------------------------------------
:- begin_tests(types_income).

test(the_two_types_in_order) :-
    findall(T, income_type(T), Types),
    Types == [salario, ingreso_extra].

test(salary_is_valid) :- income_type(salario).
test(extra_income_is_valid) :- income_type(ingreso_extra).

test(rejects_a_gift, [fail])         :- income_type(regalo).
test(rejects_a_category_name, [fail]) :- income_type(necesidad).
test(rejects_a_string, [fail])       :- income_type("salario").

:- end_tests(types_income).

%--------------------------------------------------------------------------
% saving_account_type/1: solo la cuenta global es un tipo propio
%--------------------------------------------------------------------------
:- begin_tests(types_saving_account).

test(global_is_a_type) :-
    saving_account_type(global).

test(only_one_type) :-
    findall(T, saving_account_type(T), Types),
    Types == [global].

test(normal_categories_are_not_account_types, [fail]) :-
    saving_account_type(necesidad).

:- end_tests(types_saving_account).

%--------------------------------------------------------------------------
% tc_setup/tc_cleanup: dejan categories/3 exactamente como estaba
%--------------------------------------------------------------------------
:- begin_tests(types_no_garbage).

test(setup_and_cleanup_restore_categories) :-
    findall(C-D-P, categories(C, D, P), Before),
    tc_setup,
    tc_cleanup,
    findall(C-D-P, categories(C, D, P), After),
    Before == After.

:- end_tests(types_no_garbage).
