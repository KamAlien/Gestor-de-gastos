%==================================================================================================================================
% SAVINGS ADJUSTMENT QUERIES
%===================================================================================================================================
:- ensure_loaded('savings').
:- ensure_loaded('../datos').
:- ensure_loaded('auxiliary methods/historial').
:- ensure_loaded('../rules/valid_register_operations').
:- ensure_loaded('auxiliary methods/list_auxiliaries_methods').
:- ensure_loaded('persistence/persistence_savings_adjustments').

%====================================================================================================================================
% AUXILIARY METHOD
%====================================================================================================================================
exist_adjustment(Year, Month, Day, Amount, N):-
    findall((Year, Month, Day, Amount), savings_adjustments(Year, Month, Day, Amount), Saving_adjustments),
    length(Saving_adjustments, N),
    1 =< N.
    
%====================================================================================================================================
% CREATE AND DELETE A CHANGE
%====================================================================================================================================
change_saving(Year, Month, Day, Amount):-
    valid_changes_saving(Year, Month, Day, Amount),
    assert(savings_adjustments(Year, Month, Day, Amount)),
    save_savings_adjustments.

delete_savings_adjustments(Year, Month, Day, Amount):-
    once(retract(savings_adjustments(Year, Month, Day, Amount))),
    save_savings_adjustments.

%====================================================================================================================================
% HISTORIES
%====================================================================================================================================

% ANNUAL RECORD
historial_month(Year, Message):-
    months_or_days_with_data_savings(Year, _, SortedMonths),
    format(string(Message), "Los cambios son: ~w", [SortedMonths]).

% MONTHLY RECORD
historial_savings_adj_data(Year, Month, Message):-
    months_or_days_with_data_savings(Year, Month, Sorteddays),
    format(string(Message), "Historial de cambios en los ahorros: ~w", [Sorteddays]).
