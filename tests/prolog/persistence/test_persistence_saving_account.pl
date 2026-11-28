:- encoding(utf8).
%=========================================================================================
% TESTS DE persistence_savings_accounts.pl
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../helpers_persistence').
:- ensure_loaded('../../../prolog/operations/persistence/persistence_savings_accounts').

% datos de prueba (fuera de los tests)
sa_sample([savings_account(global, "Global", S, 80),
    savings_account(necesidad, "hospital", "medico", 20)]) :- pf_special(S).
sa_old([savings_account(deseo, "viejo", "x", 100)]).

:- begin_tests(persistence_savings_accounts, [setup(pf_setup([savings_account/4])), cleanup(pf_cleanup([savings_account/4]))]).

test(round_trip) :-
    sa_sample(Samples),
    pf_round_trip(save_savings_accounts, load_savings_accounts, savings_account/4, Samples).

test(file_has_one_clause_per_fact) :-
    sa_sample(Samples),
    pf_file_content(save_savings_accounts, savings_account/4, Samples).

test(load_replaces_memory) :-
    sa_old(Old), sa_sample(New),
    pf_load_replaces(load_savings_accounts, savings_account/4, Old, New).

test(missing_file_keeps_memory) :-
    sa_sample(Samples),
    pf_missing_file_keeps(load_savings_accounts, savings_account/4, Samples).

test(ignores_other_terms) :-
    sa_sample(Samples),
    pf_ignores_other_terms(load_savings_accounts, savings_account/4, Samples).

test(broken_file_keeps_memory) :-
    sa_sample(Samples),
    pf_broken_file_keeps(load_savings_accounts, savings_account/4, Samples).

test(empty_memory_gives_empty_file) :-
    sa_sample(Samples),
    pf_empty_memory(save_savings_accounts, load_savings_accounts, savings_account/4, Samples).

test(creates_missing_directory) :-
    sa_sample(Samples),
    pf_creates_directory(save_savings_accounts, savings_account/4, Samples).

test(written_as_utf8) :-
    sa_sample(Samples),
    pf_written_as_utf8(save_savings_accounts, savings_account/4, Samples).

test(default_file_round_trip) :-
    sa_sample(Samples),
    pf_default_file(savings_accounts_file, save_savings_accounts, load_savings_accounts, savings_account/4, Samples).

:- end_tests(persistence_savings_accounts).
