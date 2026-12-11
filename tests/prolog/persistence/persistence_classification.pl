:- encoding(utf8).
%=========================================================================================
% TESTS DE persistence_classification.pl
% Las tres tablas de reglas se guardan juntas en un solo archivo.
%=========================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../helpers_persistence').
:- ensure_loaded('../../../../prolog/operations/persistence/persistence_classification').

cf_specs([text_rule/2, context_exception/3, general_description_category/2]).

cf_sample([text_rule("cine", deseo),
           text_rule(Special, necesidad),
           context_exception("hospital", "urgencia", necesidad),
           general_description_category("salidas", deseo)]) :- pf_special(Special).

cf_old([text_rule("viejo", deseo),
        context_exception("a", "b", deseo),
        general_description_category("c", necesidad)]).

cf_backup  :- cf_specs(S), pf_setup(S).
cf_restore :- cf_specs(S), pf_cleanup(S).

cf_set(Facts)  :- cf_specs(S), pf_set(S, Facts).
cf_clear       :- cf_specs(S), pf_clear(S).
cf_all(Facts)  :-
    cf_specs(S),
    findall(F, ( member(Spec, S), pf_facts(Spec, L), member(F, L) ), Facts).

:- begin_tests(persistence_classification, [setup(cf_backup), cleanup(cf_restore)]).

test(round_trip) :-
    cf_sample(Samples), cf_set(Samples),
    pf_tmp(File),
    save_classification(File),
    cf_clear,
    load_classification(File),
    cf_all(Facts), pf_delete(File),
    msort(Facts, A), msort(Samples, B),
    A == B.

test(file_has_one_clause_per_fact) :-
    cf_sample(Samples), cf_set(Samples),
    pf_tmp(File),
    save_classification(File),
    pf_read_facts(File, Terms), pf_delete(File),
    msort(Terms, A), msort(Samples, B),
    A == B.

test(load_replaces_the_three_tables) :-
    cf_old(Old), cf_sample(New), cf_set(Old),
    pf_tmp(File), pf_write_facts(File, New),
    load_classification(File),
    cf_all(Facts), pf_delete(File),
    msort(Facts, A), msort(New, B),
    A == B.

test(missing_file_keeps_the_defaults) :-
    cf_sample(Samples), cf_set(Samples),
    pf_tmp(File), pf_delete(File),
    load_classification(File),
    cf_all(Facts),
    msort(Facts, A), msort(Samples, B),
    A == B.

test(ignores_other_terms) :-
    cf_sample(Samples), cf_clear,
    pf_tmp(File), pf_write_facts(File, [other_fact(1, 2) | Samples]),
    load_classification(File),
    cf_all(Facts), pf_delete(File),
    msort(Facts, A), msort(Samples, B),
    A == B.

test(broken_file_keeps_memory) :-
    cf_sample(Samples), cf_set(Samples),
    pf_tmp(File), pf_write_text(File, "this is ( not valid prolog.\n"),
    catch(load_classification(File), error(syntax_error(_), _), true),
    cf_all(Facts), pf_delete(File),
    msort(Facts, A), msort(Samples, B),
    A == B.

test(empty_memory_gives_empty_file) :-
    cf_clear,
    pf_tmp(File),
    save_classification(File),
    pf_read_facts(File, Terms),
    Terms == [],
    cf_sample(Samples), cf_set(Samples),
    load_classification(File),
    cf_all(Facts), pf_delete(File),
    Facts == [].

test(creates_missing_directory) :-
    cf_sample(Samples), cf_set(Samples),
    tmp_file(pf_dir, Dir),
    directory_file_path(Dir, 'sub/classification.pl', File),
    \+ exists_directory(Dir),
    save_classification(File),
    exists_file(File),
    delete_directory_and_contents(Dir).

test(written_as_utf8) :-
    cf_sample(Samples), cf_set(Samples),
    pf_tmp(File),
    save_classification(File),
    setup_call_cleanup(open(File, read, S, [type(binary)]), pf_read_bytes(S, Bytes), close(S)),
    pf_delete(File),
    append(_, [195, 169 | _], Bytes), !.

test(does_not_touch_default_category) :-
    cf_sample(Samples), cf_set(Samples),
    default_category(Before),
    pf_tmp(File), save_classification(File), load_classification(File), pf_delete(File),
    default_category(After),
    Before == After.

test(default_file_round_trip, [nondet]) :-
    cf_sample(Samples), cf_set(Samples),
    classification_file(Original),
    pf_tmp(Tmp),
    setup_call_cleanup(
        ( retractall(classification_file(_)), assertz(classification_file(Tmp)) ),
        ( save_classification, cf_clear, load_classification,
          cf_all(Facts), msort(Facts, A), msort(Samples, B), A == B ),
        ( retractall(classification_file(_)), assertz(classification_file(Original)), pf_delete(Tmp) )).

:- end_tests(persistence_classification).
