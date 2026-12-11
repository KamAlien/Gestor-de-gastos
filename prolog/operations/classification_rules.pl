:- encoding(utf8).

:- ensure_loaded('../datos').
:- ensure_loaded('../confing/auto_classification').
:- ensure_loaded('../rules/valid_learned_rule').
:- ensure_loaded('persistence/persistence_learned_rules').

%=============================================================================================================================================
% OPERATIONS ON LEARNED RULES
%=============================================================================================================================================

create_learned_rule(Hint, Category, Year, Month, Day):-
    valid_learned_rule(Hint, Category, Year, Month, Day),
    words_of(Hint, [Word]),
    assertz(learned_rule(Word, Category, Year, Month, Day)),
    assertz(text_rule(Word, Category)),
    save_learned_rules.

delete_learned_rule(Hint, Category):-
    words_of(Hint, [Word]),
    learned_rule(Word, Category, _, _, _),
    retractall(learned_rule(Word, Category, _, _, _)),
    retractall(text_rule(Word, Category)),
    save_learned_rules.

classification_rule(Word, Category, learned(Year, Month, Day)):-
    learned_rule(Word, Category, Year, Month, Day).
classification_rule(Word, Category, base):-
    text_rule(Word, Category),
    \+ learned_rule(Word, Category, _, _, _).

rename_category_in_learned_rules(Old, New):-
    ground(Old), ground(New), Old \== New,
    forall(retract(learned_rule(Word, Old, Year, Month, Day)),
            assertz(learned_rule(Word, New, Year, Month, Day))),
    save_learned_rules.