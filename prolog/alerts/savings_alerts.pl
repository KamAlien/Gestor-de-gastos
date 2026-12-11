:- encoding(utf8).
:- ensure_loaded('../datos').
:- ensure_loaded('../operations/income').
:- ensure_loaded('../operations/savings').
:- ensure_loaded('../operations/expenses').
:- ensure_loaded('../operations/auxiliary methods/account_balance').

:- multifile alert/5.

%==================================================================================================================
% THE MONTH'S SAVINGS FELL BELOW ITS GOAL (ONLY IF THERE WAS INCOME).
%==================================================================================================================
alert(Year, Month, warn, low_savings, Message):-
    total_incomes(Year, Month, Income),
    Income > 0,
    categories(ahorro, _, Goal),
    Goal > 0,
    savings_percentage(Year, Month, Percent),
    Percent < Goal,
    format(string(Message), "Ahorraste ~0f% del ingreso y la meta es ~w.%", [Percent, Goal]).

%==================================================================================================================
% SAVINGS ACCOUNT WITH NEGATIVE BALANCE
%==================================================================================================================
alert(Year, Month, error, negative_account(Category, Sub), Message):-
    savings_account(Category, Sub, _, _),
    savings_account_balance(Category, Sub, Year, Month, Balance),
    Balance < 0,
    format(string(Message), "La cuenta ~w · ~w tiene saldo negativo ($~d).", [Category, Sub, Balance]).