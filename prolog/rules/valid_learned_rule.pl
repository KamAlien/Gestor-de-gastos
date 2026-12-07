:- encoding(utf8).

:- ensure_loaded('operations/date').
:- ensure_loaded('operations/classification').
:- ensure_loaded('../confing/auto_classification').

%================================================================================================================
% ACCEPTS A LEARNED RULE IF AND ONLY IF IT MEETS THE CONDITIONS
%================================================================================================================

valid_learned_rule(Hint, Category, Year, Month, Day):-
    valid_hint(Hint, Word),
    expenses_type(Category),
    hint_is_free(Word),
    Year >= 2000,
    valid_day(Year, Month, Day).

%================================================================================================================
% ACCEPTS STRING OR ATOM
%================================================================================================================
valid_hint(Hint, Word):-
    (string(Hint) ; atom(Hint)), !,
    words_of(Hint, [Word]),
    string_length(Word, Length),
    Length >= 2.

hint_is_free(Word):-
    \+ (text_rule(Row, _), normalize_text(Row, Word)).