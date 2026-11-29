:- encoding(utf8).
%=========================================================================================
% TESTS DE persistence_all.pl: load_all_data/0 y save_all_data/0
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../helpers_persistence').
:- ensure_loaded('../../../helpers_savings').
:- ensure_loaded('../../../../prolog/operations/persistence/persistence_all').
:- isolate_data_files.     % por seguridad: nunca escribe en data/

pa_specs([categories/3, expenses/7, incomes/6, savings_account/4, savings_account_percent/6,
          transfer_money/8, savings_adjustments/4,
          text_rule/2, context_exception/3, general_description_category/2]).

pa_files([categories_file, expenses_file, incomes_file, savings_accounts_file,
          savings_percents_file, transfers_file, savings_adjustments_file, classification_file]).

pa_backup  :- pa_specs(S), pf_setup(S).
pa_restore :- pa_specs(S), pf_cleanup(S), pa_delete_files.

% datos conocidos en las ocho tablas
pa_fixture :-
    pa_specs(S), pf_clear(S),
    pf_assert_all([ categories(necesidad, "Necesidades", 50), categories(deseo, "Deseos", 50),
                    expenses(2026, 3, 1, "Renta", 1000, necesidad, "alquiler"),
                    incomes(2026, 3, 2, "Salario", 1500, salario),
                    savings_account(global, "Cuenta de Ahorro global", "global", 90),
                    savings_account(deseo, "viajes", "vacaciones", 10),
                    savings_account_percent(2026, 3, 1, global, "Cuenta de Ahorro global", 90),
                    savings_account_percent(2026, 3, 1, deseo, "viajes", 10),
                    transfer_money(2026, 3, 9, global, "Cuenta de Ahorro global", deseo, "viajes", 5),
                    savings_adjustments(2026, 3, 5, 50),
                    text_rule("cine", deseo),
                    context_exception("hospital", "urgencia", necesidad),
                    general_description_category("salidas", deseo) ]),
    pa_delete_files.

pa_delete_files :-
    pa_files(Names),
    forall(member(Name, Names),
           ( Goal =.. [Name, File], call(Goal), pf_delete(File) )).

pa_snapshot(Facts) :-
    pa_specs(S),
    findall(F, ( member(Spec, S), pf_facts(Spec, L), member(F, L) ), Facts).

pa_clear_memory :- pa_specs(S), pf_clear(S).

pa_all_files_exist :-
    pa_files(Names),
    forall(member(Name, Names),
           ( Goal =.. [Name, File], call(Goal), exists_file(File) )).

:- begin_tests(persistence_all, [setup(pa_backup), cleanup(pa_restore)]).

test(save_all_writes_the_eight_files, [setup(pa_fixture)]) :-
    save_all_data,
    pa_all_files_exist.

test(round_trip_of_every_table, [setup(pa_fixture)]) :-
    pa_snapshot(Before),
    save_all_data,
    pa_clear_memory,
    load_all_data,
    pa_snapshot(After),
    Before == After.

test(each_file_has_its_own_table, [setup(pa_fixture)]) :-
    save_all_data,
    expenses_file(E), pf_read_facts(E, Es),
    Es == [expenses(2026, 3, 1, "Renta", 1000, necesidad, "alquiler")],
    transfers_file(T), pf_read_facts(T, Ts),
    Ts == [transfer_money(2026, 3, 9, global, "Cuenta de Ahorro global", deseo, "viajes", 5)],
    savings_adjustments_file(A), pf_read_facts(A, As),
    As == [savings_adjustments(2026, 3, 5, 50)],
    classification_file(C), pf_read_facts(C, Cs),
    msort(Cs, Sorted),
    msort([text_rule("cine", deseo), context_exception("hospital", "urgencia", necesidad),
           general_description_category("salidas", deseo)], Expected),
    Sorted == Expected.

test(load_all_without_files_keeps_the_memory, [setup(pa_fixture)]) :-
    pa_snapshot(Before),
    load_all_data,
    pa_snapshot(After),
    Before == After.

test(load_all_replaces_what_is_in_memory, [setup(pa_fixture)]) :-
    save_all_data,
    pf_assert_all([expenses(2026, 4, 1, "Otro", 1, deseo, "x"), incomes(2026, 4, 1, "Otro", 1, salario)]),
    load_all_data,
    pf_facts(expenses/7, E), length(E, 1),
    pf_facts(incomes/6, I), length(I, 1).

test(is_deterministic_save, [setup(pa_fixture)]) :-
    findall(x, save_all_data, L),
    L == [x].

test(is_deterministic_load, [setup(pa_fixture)]) :-
    save_all_data,
    findall(x, load_all_data, L),
    L == [x].

:- end_tests(persistence_all).
