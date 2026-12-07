:- encoding(utf8).
%=======================================================================================================================================
% VALIDATES A SAVINGS PLAN
% GOAL (AMOUNT OF MONEY), MONTHS (INTEGER), AND PRIORITIES: A LIST OF CATEGORY - MAXIMUM CUT (IN %)
% IN THE ORDER IN WHICH CUTS SHOULD BE MADE. "SAVINGS" AND "PENDING" ARE NEVER CUT.
%=======================================================================================================================================

:- ensure_loaded('../datos').

valid_savings_plan(Goal, Months, Priorities):-
    valid_plan_goal(Goal),
    valid_plan_months(Months),
    valid_plan_priorities(Priorities).

valid_plan_goal(Goal):-
    number(Goal),
    Goal > 0.

valid_plan_months(Months):-
    integer(Months),
    Months >= 1,
    Months =< 600.

valid_plan_duration(Years, Months):-
    integer(Years),
    integer(Months),
    Years >= 0,
    Months >= 0,
    Years + Months > 0.

valid_plan_priorities(Priorities):-
    is_list(Priorities),
    Priorities \== [],
    forall(member(Priority, Priorities), valid_plan_priority(Priority)),
    findall(Category, member(Category-_, Priorities), Categories),
    sort(Categories, Without_repeated),
    length(Categories, Total),
    length(Without_repeated, Total).

valid_plan_priority(Category-Max_percent):-
    atom(Category),
    Category \== ahorro,
    Category \== pendiente,
    once(categories(Category, _, _)),
    number(Max_percent),
    Max_percent >= 0,
    Max_percent =< 100.