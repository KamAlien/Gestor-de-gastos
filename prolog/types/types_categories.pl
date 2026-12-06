%====================================================================================================================
% KIND OF CATEGORIES
%====================================================================================================================

% GASTOS
expenses_type(Category):-
    categories(Category, _, _),
    Category \= ahorro,
    Category \== pendiente.
% INGRESOS
income_type(salario).
income_type(ingreso_extra).

% CUENTA DE AHORRO:
saving_account_type(global).