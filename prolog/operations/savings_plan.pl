:- encoding(utf8).
%==========================================================================================================================================================
% SAVINGS PLAN: "I want to save X in N months"
% 1) how much to set aside each month
% 2) how much is currently being saved (average of the previous 3 months with data)
% 3) the gap
% 4) which categories to cut, in the order chosen by the user, up to a maximum (%)
% 5) if the goal is still not reached: how many more months would be needed
%==========================================================================================================================================================

:- ensure_loaded(income).
:- ensure_loaded(savings).
:- ensure_loaded(expenses).
:- ensure_loaded('../datos').
:- ensure_loaded('../rules/valid_savings_plan').

plan_duration_months(Years, Months, Total):-
    valid_plan_duration(Years, Months),
    Total is Years * 12 + Months.

plan_previous_month(Year, 1, Previous_year, 12):- !, Previous_year is Year - 1.
plan_previous_month(Year, Month, Year, Previous_month):- Previous_month is Month -1.

plan_previous_months(_, _, 0, []):- !.
plan_previous_months(Year, Month, N, [Prev_year-Prev_month | Rest]):-
    plan_previous_month(Year, Month, Prev_year, Prev_month),
    N1 is N - 1,
    plan_previous_months(Prev_year, Prev_month, N1, Rest).

plan_month_has_data(Year, Month):-
    ( plan_month_income(Year, Month, Income), Income > 0
    -> true
    ; plan_month_expenses(Year, Month, Expenses), Expenses > 0
).

plan_has_data(Year-Month):- plan_month_has_data(Year, Month).

plan_window(Year, Month, Window):-
    plan_previous_months(Year, Month, 3, Candidates),
    include(plan_has_data, Candidates, With_data),
    (With_data \== []
    -> Window = With_data
    ; plan_month_has_data(Year, Month)
    -> Window = [Year-Month]
    ; Window = []
    ).

savings_plan_window_size(Year, Month, Size):-
    plan_window(Year, Month, Window),
    length(Window, Size).

plan_month_income(Year, Month, Value):-
    (total_ingresos(Year, Month, V) -> Value = V ; Value = 0 ).
plan_month_expenses(Year, Month, Value):-
    (total_gastos(Year, Month, V) -> Value = V ; Value = 0).
plan_month_saving(Year, Month, Value):-
    (total_month_saving(Year, Month, V) -> Value = V; Value = 0).
plan_month_category(Category, Year, Month, Value):-
(total_gasto_por_categoria(Category, Year, Month, V) -> Value = V ; Value = 0).

plan_mean(Values, Mean):-
    sum_list(Values, Total),
    length(Values, N),
    N > 0,
    Mean is Total/N.

plan_average_saving(Window, Average):-
    findall(S, (member(Year-Month, Window), plan_month_saving(Year, Month, S)), Savings),
    plan_mean(Savings, Average).

plan_average_spending(Category, Window, Average):-
    findall(S, (member(Year-Month, Window), plan_month_category(Category, Year, Month, S)), Spent),
    plan_mean(Spent, Average).

plan_monthly_needed(Goal, Months, Needed):-
    Needed is Goal / Months.

plan_gap(Needed, Average, Gap):-
    Gap is max(0, Needed - Average).

plan_cuts(Gap, [], [], Gap):- !.
plan_cuts(Gap, [item(Category, Max_percent, Spent) | Rest],
                [cut(Category, Spent, Cut, Available) | Cuts], Remaining):-
                    Available is Spent * Max_percent/100,
                    Cut is min(Available, Gap),
                    Left is Gap - Cut,
                    plan_cuts(Left, Rest, Cuts, Remaining).

plan_total_available(Cuts, Total):-
    findall(A, member(cut(_, _, _, A), Cuts), List),
    sum_list(List, Total).

plan_status(Gap, _, _, _, _, _, already, 0):-
    Gap =< 0.005, !.

plan_status(_, Remaining, _, _, _, _, with_cuts, 0):-
    Remaining =< 0.005, !.

plan_status(_, _, Average, Available, Goal, Months, more_months, Extra):-
    Max_saving is Average + Available,
    Max_saving > 0, !,
    Needed_months is ceiling(Goal / Max_saving),
    Extra is max(1, Needed_months - Months).

plan_status(_, _, _, _, _, _, impossible, 0).

plan_items(_, [], []):- !.
plan_items(Window, [Category-Max_percent | Rest], [item(Category, Max_percent, Spent) | Items]):-
    plan_average_spending(Category, Window, Spent),
    plan_items(Window, Rest, Items).

savings_plan_data(Year, Month, Goal, Months, Priorities, plan(Needed, Average, Gap, Cuts, Remaining, Status, Extra)):-
    valid_savings_plan(Goal, Months, Priorities),
    plan_monthly_needed(Goal, Months, Needed),
    plan_window(Year, Month, Window),
    (Window == []
    -> Average = 0, Gap = Needed, Cuts = [], Remaining = Needed, Status = no_data, Extra = 0
    ; plan_average_saving(Window, Average),
    plan_gap(Needed, Average, Gap),
    plan_items(Window, Priorities, Items),
    plan_cuts(Gap, Items, Cuts, Remaining),
    plan_total_available(Cuts, Available),
    plan_status(Gap, Remaining, Average, Available, Goal, Months, Status, Extra)
    ).

savings_plan(Year, Month, Goal, Months, Priorities, Needed, Average, Gap, Remaining, Status, Extra):-
    savings_plan_data(Year, Month, Goal, Months, Priorities, plan(Needed, Average, Gap, _, Remaining, Status, Extra)).

savings_plan_cut(Year, Month, Goal, Months, Priorities, Category, Spent, Cut, Available):-
    savings_plan_data(Year, Month, Goal, Months, Priorities, plan(_, _, _, Cuts, _, _, _)),
    member(cut(Category, Spent, Cut, Available), Cuts).