%===========================================================================================================================
% EXPENSE OPERATIONS
%===========================================================================================================================
:- ensure_loaded('../datos').
:- ensure_loaded(income).
:- ensure_loaded('auxiliary methods/compare_with_lastmonth').
:- ensure_loaded('auxiliary methods/historial').
:- ensure_loaded(classification).
:- ensure_loaded('../rules/valid_register_operations').

%====================================================================================================================================
% CONNECTOR
%====================================================================================================================================
expenses_amount(Year, Month, Day, Description, Amount, Category):- 
    expenses(Year, Month, Day, Description, Amount, Category, _).

%====================================================================================================================================
% CREATE AN EXPENSE
%====================================================================================================================================
create_expenses(Year, Month, Day, Description, Amount, Category, General_Description):-
    ground(expenses(Year, Month, Day, Description, Amount, Category, General_Description)),
    valid_expenses(Year, Month, Day, Description, Amount, Category, General_Description),
    assertz(expenses(Year, Month, Day, Description, Amount, Category, General_Description)),
    save_expenses.
%====================================================================================================================================
% DELETE AN EXPENSE
%====================================================================================================================================
delete_expense(Year, Month, Day, Description, Amount, Category, General_Description):-
    ground(expenses(Year, Month, Day, Description, Amount, Category, General_Description)),
    once(retract(expenses(Year, Month, Day, Description, Amount, Category, General_Description))),
    save_expenses.

%====================================================================================================================================
% TOTAL EXPENSES BY CATEGORY
%===========================================================================================================================
total_gasto_por_categoria(Categoria, Year, Month, Total):-
    findall(Monto, expenses_amount(Year, Month, _, _, Monto, Categoria), Lista),
    sum_list(Lista, Total).


%===========================================================================================================================
% TOTAL EXPENSES
%===========================================================================================================================

total_gastos(Year, Month, Total):-
findall(Monto, expenses_amount(Year, Month, _, _, Monto, _), Lista),
sum_list(Lista, Total).

%====================================================================================================================================
% COMPARISON WITH THE PREVIOUS MONTH
%====================================================================================================================================
compare_expenses(Year, Month, Rest, Message):-
    compare_with_lastmonth(expenses_amount, expenses_amount, Year, Month, Rest, Message).


%====================================================================================================================================
% EXPENSE PERCENTAGE
%====================================================================================================================================
% EXPENSE PERCENTAGE BY CATEGORY
porcentaje_gasto_por_categoria(Category, Year, Month, Porcentaje):-
    total_ingresos(Year, Month, Total),
    Total > 0,
    total_gasto_por_categoria(Category, Year, Month, Gasto),
    Porcentaje is (Gasto / Total) * 100.


% TOTAL EXPENSE PERCENTAGE
porcentaje_gasto_total(Year, Month, Porcentaje):-
    total_ingresos(Year, Month, Total),
    Total > 0,
    total_gastos(Year, Month, Gastos),
    Porcentaje is (Gastos / Total) * 100.


%====================================================================================================================================
% HISTORY
%====================================================================================================================================
historial_days_by_category(Year, Month, Category, Message):-
    months_or_days_with_data(Year, Month, Category, expenses_amount,Sorteddays),
    format(string(Message), "Historial de gastos por categoria ~w: ~w", [Category, Sorteddays]).

historial_days_with_data(Year, Month, Message):-
    months_or_days_with_data(Year, Month, _, expenses_amount,Sorteddays),
    format(string(Message), "Historial de gastos: ~w", [Sorteddays]).

historial_expenses_by_category(Year, Category, Message):-
    months_or_days_with_data(Year, _, Category, expenses_amount,SortedMonths),
    format(string(Message), "Historial de gastos por categoria ~w: ~w", [Category, SortedMonths]).


%===========================================================================================================================
% ANNUAL RECORD OF TOTAL EXPENSES
%===========================================================================================================================
historial_expenses(Year, Message):-
    months_or_days_with_data(Year, _, _, expenses_amount,SortedList),
    format(string(Message), "Historial de gastos totales: ~w", [SortedList]).

%====================================================================================================================================
% AUTOMATIC CLASSIFICATION
%====================================================================================================================================
create_expenses_with_auto_clas(Year, Month, Day, Description, Amount, _, General_Description):-
    classify_expense(Description, General_Description, Category),
    create_expenses(Year, Month, Day, Description, Amount, Category, General_Description).

%====================================================================================================================================
% WHEN A CATEGORY IS UPDATED
%====================================================================================================================================
rename_category_in_expenses(Old, New):-
    ground(Old), ground(New), Old \== New,
    forall( retract(expenses(Y, M, D, Desc, Amount, Old, G)),
            assertz(expenses(Y, M, D, Desc, Amount, New, G))).