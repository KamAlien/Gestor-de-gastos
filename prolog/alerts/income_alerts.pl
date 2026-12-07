:- encoding(utf8).
:- ensure_loaded('../datos').

:- multifile alert/5.

%==================================================================================================================
% THERE ARE EXPENSES BUT NO INCOME
%==================================================================================================================
alert(Year, Month, warn, no_income, "Hay gastos este mes pero no registraste ningún ingreso."):-
    aggregate_all(count, incomes(Year, Month, _, _, _, _), 0),
    aggregate_all(count, expenses(Year, Month, _, _, _, _, _), Spent),
    Spent > 0.
