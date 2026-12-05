:- encoding(utf8).
% Ayudas de los tests del plan de ahorro. Van FUERA de begin_tests para que assertz/retractall
% creen y borren hechos globales (dentro de un test serian hechos locales del modulo del test).
% Los tests usan como "mes de hoy" diciembre de 2026; los 3 meses anteriores son sep, oct y nov.

sp_clean:-
    retractall(incomes(_, _, _, _, _, _)),
    retractall(expenses(_, _, _, _, _, _, _)),
    retractall(savings_adjustments(_, _, _, _)),
    retractall(categories(_, _, _)).

sp_fixture:-
    sp_clean,
    assertz(categories(necesidad, "Gastos basicos", 50)),
    assertz(categories(deseo, "Gustos", 30)),
    assertz(categories(ahorro, "Ahorro", 20)).

% Un mes completo: ingreso, gasto en necesidad y gasto en deseo (ahorra Ingreso - Nec - Des)
sp_month(Year, Month, Income, Need, Want):-
    assertz(incomes(Year, Month, 1, "Salario", Income, salario)),
    assertz(expenses(Year, Month, 5, "gasto n", Need, necesidad, "general")),
    assertz(expenses(Year, Month, 6, "gasto d", Want, deseo, "general")).

% Tres meses iguales (sep, oct, nov): ahorra 250 al mes (1000 - 500 - 250)
sp_three_months:-
    sp_month(2026, 9, 1000, 500, 250),
    sp_month(2026, 10, 1000, 500, 250),
    sp_month(2026, 11, 1000, 500, 250).

% Un ajuste manual de ahorro (positivo o negativo)
sp_adjust(Year, Month, Day, Amount):-
    assertz(savings_adjustments(Year, Month, Day, Amount)).

sp_close(A, B):- abs(A - B) < 0.01.