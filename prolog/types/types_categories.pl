%====================================================================================================================
% CATEGORY TYPES
%====================================================================================================================

% EXPENSES
expenses_type(Category):-
    categories(Category, _, _),
    Category \= ahorro,
    Category \== pendiente.
% INCOME
income_type(salario).
income_type(ingreso_extra).

% SAVINGS ACCOUNT:
saving_account_type(global).