%===========================================================================
% DATES
%===========================================================================

% LEAP YEAR: divisible by 4, but century years only if divisible by 400
leap_year(Year) :-
    Year mod 4 =:= 0,
    ( Year mod 100 =\= 0 ; Year mod 400 =:= 0 ).

% DAYS IN A MONTH: days_in_month(Year, Month, Days)
days_in_month(_, 1, 31).
days_in_month(Year, 2, 29) :- leap_year(Year).
days_in_month(Year, 2, 28) :- \+ leap_year(Year).
days_in_month(_, 3, 31).
days_in_month(_, 4, 30).
days_in_month(_, 5, 31).
days_in_month(_, 6, 30).
days_in_month(_, 7, 31).
days_in_month(_, 8, 31).
days_in_month(_, 9, 30).
days_in_month(_, 10, 31).
days_in_month(_, 11, 30).
days_in_month(_, 12, 31).

% A DAY IS VALID IF IT IS BETWEEN 1 AND THE NUMBER OF DAYS IN THAT MONTH
valid_day(Year, Month, Day) :-
    integer(Year),
    integer(Month),
    integer(Day),
    days_in_month(Year, Month, Days),
    between(1, Days, Day).