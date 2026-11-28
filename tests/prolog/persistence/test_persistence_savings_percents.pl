:- encoding(utf8).
%=========================================================================================
% TESTS DE persistence_savings_percents.pl
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../helpers_persistence').
:- ensure_loaded('../../../prolog/operations/persistence/persistence_saving_percent').

% datos de prueba (fuera de los tests)
sp_sample([savings_account_percent(2026, 3, 2, global, S, 70),
    savings_account_percent(2026, 3, 2, necesidad, "hospital", 30)]) :- pf_special(S).
sp_old([savings_account_percent(2025, 1, 1, deseo, "viejo", 5)]).

:- begin_tests(persistence_savings_percents, [setup(pf_setup([savings_account_percent/6])), cleanup(pf_cleanup([savings_account_percent/6]))]).

test(round_trip) :-
    sp_sample(Samples),
    pf_round_trip(save_savings_percents, load_savings_percents, savings_account_percent/6, Samples).

test(file_has_one_clause_per_fact) :-
    sp_sample(Samples),
    pf_file_content(save_savings_percents, savings_account_percent/6, Samples).

test(load_replaces_memory) :-
    sp_old(Old), sp_sample(New),
    pf_load_replaces(load_savings_percents, savings_account_percent/6, Old, New).

test(missing_file_keeps_memory) :-
    sp_sample(Samples),
    pf_missing_file_keeps(load_savings_percents, savings_account_percent/6, Samples).

test(ignores_other_terms) :-
    sp_sample(Samples),
    pf_ignores_other_terms(load_savings_percents, savings_account_percent/6, Samples).

test(broken_file_keeps_memory) :-
    sp_sample(Samples),
    pf_broken_file_keeps(load_savings_percents, savings_account_percent/6, Samples).

test(empty_memory_gives_empty_file) :-
    sp_sample(Samples),
    pf_empty_memory(save_savings_percents, load_savings_percents, savings_account_percent/6, Samples).

test(creates_missing_directory) :-
    sp_sample(Samples),
    pf_creates_directory(save_savings_percents, savings_account_percent/6, Samples).

test(written_as_utf8) :-
    sp_sample(Samples),
    pf_written_as_utf8(save_savings_percents, savings_account_percent/6, Samples).

test(default_file_round_trip, [nondet]) :-
    sp_sample(Samples),
    pf_default_file(savings_percents_file, save_savings_percents, load_savings_percents, savings_account_percent/6, Samples).

:- end_tests(persistence_savings_percents).
