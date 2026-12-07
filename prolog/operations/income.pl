%===========================================================================================================================
% INCOME OPERATIONS
%===========================================================================================================================
:- ensure_loaded('../datos').
:- ensure_loaded('auxiliary methods/compare_with_lastmonth').
:- ensure_loaded('auxiliary methods/historial').
:- ensure_loaded('../rules/valid_register_operations').

%===========================================================================================================================
% TOTAL INCOME BY TYPE
%===========================================================================================================================
total_ingreso_por_tipo(Tipo, Year, Month, Total):-
    findall(Monto, incomes(Year, Month, _, _, Monto, Tipo), Lista),
    sum_list(Lista, Total).


%===========================================================================================================================
% TOTAL INCOME
%===========================================================================================================================
total_ingresos(Year, Month, Total):-
    findall(Monto, incomes(Year, Month, _, _, Monto, _), Lista),
    sum_list(Lista, Total).


%===========================================================================================================================
% COMPARISON WITH LAST MONTH
%===========================================================================================================================
compare_income(Year, Month, Rest, Message):-
    compare_with_lastmonth(incomes, incomes, Year, Month, Rest, Message).


%===========================================================================================================================
% ANNUAL DATA RECORD BY CATEGORY
%===========================================================================================================================
historial_incomes_by_category(Year, Category, Message):-
    months_or_days_with_data(Year, _, Category, incomes,SortedMonth),
    format(string(Message), "Historial de ingresos por categoria ~w: ~w", [Category, SortedMonth]).


%===========================================================================================================================
% ANNUAL RECORD OF TOTAL DATA
%===========================================================================================================================
historial_incomes(Year, Message):-
    months_or_days_with_data(Year, _, _,incomes, SortedMonth),
    format(string(Message), "Historial de ingresos totales: ~w", [SortedMonth]).


%===========================================================================================================================
% MONTHLY RECORD BY CATEGORY
% Input data: Year, Month, Category,
%===========================================================================================================================
historial_income_days_by_category(Year, Month, Category, Message):-
    months_or_days_with_data(Year, Month, Category, incomes,Sorteddays),
    format(string(Message), "Historial de ingresos por categoria ~w: ~w", [Category, Sorteddays]).

%===========================================================================================================================
% COMPLETE MONTHLY RECORD
%===========================================================================================================================
historial_income_days_with_data(Year, Month, Message):-
    months_or_days_with_data(Year, Month, _, incomes, Sorteddays),
    format(string(Message), "Historial de ingresos: ~w", [Sorteddays]).

%===========================================================================================================================
% CREATE AND DELETE AN INCOME
%===========================================================================================================================
create_incomes(Year, Month, Day, Description, Amount, Type):-
    ground(incomes(Year, Month, Day, Description, Amount, Type)),
    valid_incomes(Year, Month, Day, Description, Amount, Type),
    assertz(incomes(Year, Month, Day, Description, Amount, Type)),
    save_incomes.

delete_incomes(Year, Month, Day, Description, Amount, Type):-
    ground(incomes(Year, Month, Day, Description, Amount, Type)),
    once(retract(incomes(Year, Month, Day, Description, Amount, Type))),
    save_incomes.