:- encoding(utf8).
%=========================================================================================
% TESTS DE persistence_savings_adjustments.pl
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../helpers_persistence').
:- ensure_loaded('../../../prolog/operations/persistence/persistence_savings_adjustments').

% datos de prueba (fuera de los tests)
sj_sample([savings_adjustments(2026, 3, 5, 100),
    savings_adjustments(2026, 3, 6, -50)]).
sj_old([savings_adjustments(2025, 1, 1, 7)]).

:- begin_tests(persistence_savings_adjustments, [setup(pf_setup([savings_adjustments/4])), cleanup(pf_cleanup([savings_adjustments/4]))]).

test(round_trip) :-
    sj_sample(Samples),
    pf_round_trip(save_savings_adjustments, load_savings_adjustments, savings_adjustments/4, Samples).

test(file_has_one_clause_per_fact) :-
    sj_sample(Samples),
    pf_file_content(save_savings_adjustments, savings_adjustments/4, Samples).

test(load_replaces_memory) :-
    sj_old(Old), sj_sample(New),
    pf_load_replaces(load_savings_adjustments, savings_adjustments/4, Old, New).

test(missing_file_keeps_memory) :-
    sj_sample(Samples),
    pf_missing_file_keeps(load_savings_adjustments, savings_adjustments/4, Samples).

test(ignores_other_terms) :-
    sj_sample(Samples),
    pf_ignores_other_terms(load_savings_adjustments, savings_adjustments/4, Samples).

test(broken_file_keeps_memory) :-
    sj_sample(Samples),
    pf_broken_file_keeps(load_savings_adjustments, savings_adjustments/4, Samples).

test(empty_memory_gives_empty_file) :-
    sj_sample(Samples),
    pf_empty_memory(save_savings_adjustments, load_savings_adjustments, savings_adjustments/4, Samples).

test(creates_missing_directory) :-
    sj_sample(Samples),
    pf_creates_directory(save_savings_adjustments, savings_adjustments/4, Samples).

test(default_file_round_trip) :-
    sj_sample(Samples),
    pf_default_file(savings_adjustments_file, save_savings_adjustments, load_savings_adjustments, savings_adjustments/4, Samples).

:- end_tests(persistence_savings_adjustments).
