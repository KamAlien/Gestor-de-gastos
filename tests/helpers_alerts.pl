:- encoding(utf8).
% Ayudas compartidas por los tests de alertas. Van FUERA de begin_tests para que
% los assertz creen hechos globales y no hechos locales del módulo del test.
% (Si cargas el proyecto con otro archivo, ajusta la ruta del ensure_loaded en cada test.)

al_fixture :-
    al_clean,
    assertz(categories(necesidad, "Gastos básicos", 50)),
    assertz(categories(deseo, "Gustos", 30)),
    assertz(categories(ahorro, "Ahorro", 20)),
    assertz(categories(pendiente, "Sin clasificar", 0)).
al_income(A) :- assertz(incomes(2026, 11, 1, "Salario", A, salario)).
al_expense(A, C) :- assertz(expenses(2026, 11, 5, "gasto", A, C, "general")).
al_category(N, D, P) :- assertz(categories(N, D, P)).
al_clean :-
    retractall(incomes(_,_,_,_,_,_)), retractall(expenses(_,_,_,_,_,_,_)),
    retractall(categories(_,_,_)).
