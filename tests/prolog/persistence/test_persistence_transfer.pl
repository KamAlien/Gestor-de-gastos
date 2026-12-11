:- encoding(utf8).
%=========================================================================================
% TESTS DE persistence_transfers.pl
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../helpers_persistence').
:- ensure_loaded('../../../prolog/operations/persistence/persistence_transfer').

% datos de prueba (fuera de los tests)
tr_sample([transfer_money(2026, 3, 2, necesidad, S, deseo, "viajes", 10),
    transfer_money(2026, 3, 9, deseo, "viajes", necesidad, "hospital", 5)]) :- pf_special(S).
tr_old([transfer_money(2025, 1, 1, deseo, "a", deseo, "b", 1)]).

:- begin_tests(persistence_transfers, [setup(pf_setup([transfer_money/8])), cleanup(pf_cleanup([transfer_money/8]))]).

test(round_trip) :-
    tr_sample(Samples),
    pf_round_trip(save_transfers, load_transfers, transfer_money/8, Samples).

test(file_has_one_clause_per_fact) :-
    tr_sample(Samples),
    pf_file_content(save_transfers, transfer_money/8, Samples).

test(load_replaces_memory) :-
    tr_old(Old), tr_sample(New),
    pf_load_replaces(load_transfers, transfer_money/8, Old, New).

test(missing_file_keeps_memory) :-
    tr_sample(Samples),
    pf_missing_file_keeps(load_transfers, transfer_money/8, Samples).

test(ignores_other_terms) :-
    tr_sample(Samples),
    pf_ignores_other_terms(load_transfers, transfer_money/8, Samples).

test(broken_file_keeps_memory) :-
    tr_sample(Samples),
    pf_broken_file_keeps(load_transfers, transfer_money/8, Samples).

test(empty_memory_gives_empty_file) :-
    tr_sample(Samples),
    pf_empty_memory(save_transfers, load_transfers, transfer_money/8, Samples).

test(creates_missing_directory) :-
    tr_sample(Samples),
    pf_creates_directory(save_transfers, transfer_money/8, Samples).

test(written_as_utf8) :-
    tr_sample(Samples),
    pf_written_as_utf8(save_transfers, transfer_money/8, Samples).

test(default_file_round_trip, [nondet]) :-
    tr_sample(Samples),
    pf_default_file(transfers_file, save_transfers, load_transfers, transfer_money/8, Samples).

:- end_tests(persistence_transfers).
