:- encoding(utf8).

:- ensure_loaded('../../datos').
:- ensure_loaded(persistence_common).
:- ensure_loaded('../../confing/auto_classification').

:- dynamic learned_rules_file/1.
learned_rules_file('data/learned_rules.pl').

save_learned_rules:-
    learned_rules_file(File),
    save_learned_rules(File).

save_learned_rules(File):-
    file_directory_name(File, Dir),
    make_directory_path(Dir),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        forall(learned_rule(Word, Category, Year, Month, Day),
               portray_clause(Stream, learned_rule(Word, Category, Year, Month, Day))),
        close(Stream)).

load_learned_rules:-
    learned_rules_file(File),
    load_learned_rules(File).

load_learned_rules(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
        close(Stream)),
    forget_learned_rules,
    forall(member(learned_rule(Word, Category, Year, Month, Day), Terms),
           restore_learned_rule(Word, Category, Year, Month, Day)).
load_learned_rules(_).

% Vacia lo aprendido en memoria (y su text_rule) para poder recargar sin duplicar
forget_learned_rules:-
    forall(retract(learned_rule(Word, Category, _, _, _)),
           retractall(text_rule(Word, Category))).

restore_learned_rule(Word, Category, Year, Month, Day):-
    assertz(learned_rule(Word, Category, Year, Month, Day)),
    (   text_rule(Word, Category)
    ->  true
    ;   assertz(text_rule(Word, Category))
    ).
