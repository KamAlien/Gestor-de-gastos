:- encoding(utf8).
%=========================================================================================
% PRUEBAS DE FECHAS: leap_year/1, days_in_month/3 y valid_day/3
% (el archivo donde viven: rules/operations/date.pl; si el tuyo se llama distinto,
%  cambia solo la linea del ensure_loaded de abajo)
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../../prolog/rules/operations/date').

% ayudante (fuera de los tests): cuantas soluciones tiene un objetivo
dt_solutions(Goal, N) :- findall(x, Goal, L), length(L, N).

% ayudante: dias del anio sumando los dias de los 12 meses
dt_days_of_year(Year, Total) :-
    findall(D, ( between(1, 12, M), once(days_in_month(Year, M, D)) ), Days),
    sum_list(Days, Total).

%-----------------------------------------------------------------------------------------
% leap_year/1
%-----------------------------------------------------------------------------------------
:- begin_tests(leap_year).

test(divisible_by_4_is_leap) :-
    forall(member(Y, [4, 8, 1996, 2004, 2024, 2028]), once(leap_year(Y))).

test(not_divisible_by_4_is_not_leap) :-
    forall(member(Y, [1, 2, 3, 2023, 2025, 2026, 2027]), \+ leap_year(Y)).

test(century_years_are_not_leap_unless_divisible_by_400) :-
    forall(member(Y, [1700, 1800, 1900, 2100, 2200, 2300]), \+ leap_year(Y)).

test(century_years_divisible_by_400_are_leap) :-
    forall(member(Y, [1600, 2000, 2400, 2800]), once(leap_year(Y))).

test(has_at_most_one_solution) :-
    forall(member(Y, [2024, 2000, 1900, 2023]), ( dt_solutions(leap_year(Y), N), N =< 1 )).

:- end_tests(leap_year).

%-----------------------------------------------------------------------------------------
% days_in_month/3
%-----------------------------------------------------------------------------------------
:- begin_tests(days_in_month).

test(months_with_31_days) :-
    forall(member(M, [1, 3, 5, 7, 8, 10, 12]), ( once(days_in_month(2023, M, D)), D =:= 31 )).

test(months_with_30_days) :-
    forall(member(M, [4, 6, 9, 11]), ( once(days_in_month(2023, M, D)), D =:= 30 )).

test(february_in_a_normal_year_has_28) :-
    forall(member(Y, [2023, 2025, 1900, 2100]), ( once(days_in_month(Y, 2, D)), D =:= 28 )).

test(february_in_a_leap_year_has_29) :-
    forall(member(Y, [2024, 2000, 2400]), ( once(days_in_month(Y, 2, D)), D =:= 29 )).

test(the_other_months_do_not_depend_on_the_year) :-
    forall(( member(Y, [1900, 2000, 2023, 2024]), member(M, [1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) ),
           ( once(days_in_month(2023, M, A)), once(days_in_month(Y, M, B)), A =:= B )).

test(invalid_months_have_no_days) :-
    forall(member(M, [0, -1, 13, 14, 100]), \+ days_in_month(2024, M, _)).

test(each_month_has_exactly_one_answer) :-
    forall(( member(Y, [2023, 2024, 1900, 2000]), between(1, 12, M) ),
           ( dt_solutions(days_in_month(Y, M, _), N), N =:= 1 )).

test(a_normal_year_has_365_days) :-
    forall(member(Y, [2023, 2025, 1900]), ( dt_days_of_year(Y, T), T =:= 365 )).

test(a_leap_year_has_366_days) :-
    forall(member(Y, [2024, 2000]), ( dt_days_of_year(Y, T), T =:= 366 )).

test(enumerates_the_12_months) :-
    findall(M, days_in_month(2023, M, _), Months),
    Months == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].

:- end_tests(days_in_month).

%-----------------------------------------------------------------------------------------
% valid_day/3: fechas correctas
%-----------------------------------------------------------------------------------------
:- begin_tests(valid_day).

test(first_day_of_every_month) :-
    forall(between(1, 12, M), once(valid_day(2023, M, 1))).

test(last_day_of_every_month) :-
    forall(( member(Y, [2023, 2024]), between(1, 12, M) ),
           ( once(days_in_month(Y, M, Last)), once(valid_day(Y, M, Last)) )).

test(the_day_after_the_last_is_not_valid) :-
    forall(( member(Y, [2023, 2024]), between(1, 12, M) ),
           ( once(days_in_month(Y, M, Last)), Next is Last + 1, \+ valid_day(Y, M, Next) )).

test(day_zero_and_negative_days_are_not_valid) :-
    forall(( between(1, 12, M), member(D, [0, -1, -15]) ), \+ valid_day(2024, M, D)).

test(february_29_in_a_leap_year) :-
    forall(member(Y, [2024, 2000, 2400]), once(valid_day(Y, 2, 29))).

test(february_29_in_a_normal_year_is_not_valid) :-
    forall(member(Y, [2023, 2025, 1900, 2100]), \+ valid_day(Y, 2, 29)).

test(february_28_is_always_valid) :-
    forall(member(Y, [2023, 2024, 1900, 2000]), once(valid_day(Y, 2, 28))).

test(day_31_in_months_with_30_days_is_not_valid) :-
    forall(member(M, [4, 6, 9, 11]), \+ valid_day(2024, M, 31)).

test(day_31_in_months_with_31_days_is_valid) :-
    forall(member(M, [1, 3, 5, 7, 8, 10, 12]), once(valid_day(2024, M, 31))).

test(invalid_months_are_not_valid) :-
    forall(member(M, [0, -1, 13, 20]), \+ valid_day(2024, M, 1)).

test(a_valid_date_has_exactly_one_answer) :-
    forall(member(Date, [d(2024, 2, 29), d(2023, 1, 1), d(2023, 12, 31), d(2000, 2, 29)]),
           ( Date = d(Y, M, D), dt_solutions(valid_day(Y, M, D), N), N =:= 1 )).

test(a_normal_year_has_365_valid_days) :-
    findall(M-D, ( between(1, 12, M), between(1, 31, D), valid_day(2023, M, D) ), Days),
    length(Days, 365).

test(a_leap_year_has_366_valid_days) :-
    findall(M-D, ( between(1, 12, M), between(1, 31, D), valid_day(2024, M, D) ), Days),
    length(Days, 366).

:- end_tests(valid_day).

%-----------------------------------------------------------------------------------------
% valid_day/3: argumentos que no son numeros enteros deben FALLAR, no dar error
% (si estos tests fallan, agrega los integer(...) que te indico en la respuesta)
%-----------------------------------------------------------------------------------------
:- begin_tests(valid_day_rejects_bad_arguments).

test(a_decimal_day_is_not_valid) :- \+ valid_day(2024, 1, 1.5).
test(a_text_day_is_not_valid) :- \+ valid_day(2024, 1, x).
test(a_string_day_is_not_valid) :- \+ valid_day(2024, 1, "5").
test(a_decimal_month_is_not_valid) :- \+ valid_day(2024, 1.5, 1).
test(a_text_month_is_not_valid) :- \+ valid_day(2024, enero, 1).
test(a_text_year_is_not_valid) :- \+ valid_day(abc, 1, 1).
test(a_text_year_in_february_is_not_valid) :- \+ valid_day(abc, 2, 1).
test(a_decimal_year_is_not_valid) :- \+ valid_day(2023.5, 2, 1).
test(an_unbound_year_is_not_valid) :- \+ valid_day(_, 2, 1).
test(an_unbound_month_is_not_valid) :- \+ valid_day(2024, _, 1).
test(an_unbound_day_is_not_valid) :- \+ valid_day(2024, 2, _).

:- end_tests(valid_day_rejects_bad_arguments).
