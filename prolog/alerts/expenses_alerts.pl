:- encoding(utf8).
:- ensure_loaded('../datos').
:- ensure_loaded('../operations/expenses').
:- ensure_loaded('../operations/income').

:- multifile alert/5.

%==================================================================================================================
% SPENDING EXCEEDS INCOME
%==================================================================================================================
alert(Year, Month, error, deficit, Message):-
    total_expenses(Year, Month, Spent),
    total_incomes(Year, Month, Income),
    Spent > Income,
    Extra is Spent - Income,
    format(string(Message), "Gastaste $~d más de lo que ingresaste este mes.", [Extra]).

%==================================================================================================================
% WHEN THE SPENDING PERCENTAGE EXCEEDS THE PROPOSED TARGET
%==================================================================================================================
alert(Year, Month, warn, over_budget(Category), Message):-
    categories(Category, _, Goal),
    Goal > 0,
    Category \== ahorro,
    Category \== pendiente,
    spending_percentage_by_category(Category, Year, Month, Percent),
    Percent > Goal,
    format(string(Message), "En ~w llevas ~0f% del ingreso y la meta es ~w%.", [Category, Percent, Goal]).

%==================================================================================================================
% UNCLASSIFIED EXPENSES
%==================================================================================================================
alert(Year, Month, warn, pending, Message):-
    aggregate_all(count, expenses(Year, Month, _, _, _, pendiente, _), Count),
    Count > 0,
    (Count =:= 1
    -> Message = "1 gasto no se pudo clasificar solo."
    ; format(string(Message), "~d gastos no se pudieron clasificar solos.", [Count])
    ).
