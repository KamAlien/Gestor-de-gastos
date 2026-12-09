:- encoding(utf8).

:- multifile alert/5.
:- discontiguous alert/5.

:- ensure_loaded(income_alerts).
:- ensure_loaded(savings_alerts).
:- ensure_loaded(expenses_alerts).

%==================================================================================================================
% COLLECTS ALERTS AND SORTS ERRORS BEFORE WARNINGS
%==================================================================================================================
alerts(Year, Month, List):-
    findall(Rank-alert(Level, Code, Message),
            (alert(Year, Month, Level, Code, Message), alert_rank(Level, Rank)),
            Pairs),
    keysort(Pairs, Sorted),
    pairs_values(Sorted, List).

alert_rank(error, 0).
alert_rank(warn, 1).