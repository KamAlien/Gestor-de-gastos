%==================================================================================================================================
% CONSULTAS DE CAMBIO DE AHORRO
%===================================================================================================================================
:- ensure_loaded('../datos').
:- ensure_loaded('auxiliary methods/historial').
:- ensure_loaded('auxiliary methods/list_auxiliaries_methods').
:- ensure_loaded('savings').
:- ensure_loaded('../rules/valid_register_operations').
:- ensure_loaded('persistence/persistence_savings_adjustments').

%====================================================================================================================================
%  EXISTE EL AJUSTE?
%====================================================================================================================================
exist_adjustment(Year, Month, Day, Amount, N):-
    findall((Year, Month, Day, Amount), savings_adjustments(Year, Month, Day, Amount), Saving_adjustments),
    length(Saving_adjustments, N),
    1 =< N.
    
%====================================================================================================================================
% CREAR UN NUEVO CAMBIO
%====================================================================================================================================
change_saving(Year, Month, Day, Amount):-
    valid_changes_saving(Year, Month, Day, Amount),
    assert(savings_adjustments(Year, Month, Day, Amount)),
    save_savings_adjustments.

%====================================================================================================================================
% ELIMINAR UN CAMBIO
%====================================================================================================================================
delete_savings_adjustments(Year, Month, Day, Amount):-
    once(retract(savings_adjustments(Year, Month, Day, Amount))),
    save_savings_adjustments.

%====================================================================================================================================
% HISTORIALES
%====================================================================================================================================

% REGISTRO ANUAL
historial_month(Year, Message):-
    months_or_days_with_data_savings(Year, _, SortedMonths),
    format(string(Message), "Los cambios son: ~w", [SortedMonths]).

% REGISTRO MENSUAL
historial_savings_adj_data(Year, Month, Message):-
    months_or_days_with_data_savings(Year, Month, Sorteddays),
    format(string(Message), "Historial de cambios en los ahorros: ~w", [Sorteddays]).
