:- encoding(utf8).
%=========================================================================================
% GUARDAR Y CARGAR LAS REGLAS DE CLASIFICACION AUTOMATICA
% Las tres tablas van juntas en un solo archivo (data/classification.pl):
%   text_rule(Hint, Category)
%   context_exception(General_description, Hint, Category)
%   general_description_category(General_description, Category)
% Si el archivo no existe, se quedan las reglas por defecto de confing/auto_classification.pl
%=========================================================================================
:- ensure_loaded('../../confing/auto_classification').
:- ensure_loaded(persistence_common).
:- ensure_loaded('../../learned_rules_data').

:- dynamic classification_file/1.
classification_file('data/classification.pl').

save_classification:-
    classification_file(File),
    save_classification(File).

save_classification(File):-
    ensure_parent_directory(File),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        ( forall(( text_rule(Hint, Category),
                   \+ learned_rule(Hint, Category, _, _, _) ),
                 portray_clause(Stream, text_rule(Hint, Category))),
          forall(context_exception(General, Hint, Category),
                 portray_clause(Stream, context_exception(General, Hint, Category))),
          forall(general_description_category(General, Category),
                 portray_clause(Stream, general_description_category(General, Category))) ),
        close(Stream)).

load_classification:-
    classification_file(File),
    load_classification(File).

load_classification(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
        close(Stream)),
    retractall(text_rule(_, _)),
    retractall(context_exception(_, _, _)),
    retractall(general_description_category(_, _)),
    forall(member(text_rule(Hint, Category), Terms),
           assertz(text_rule(Hint, Category))),
    forall(member(context_exception(General, Hint, Category), Terms),
           assertz(context_exception(General, Hint, Category))),
    forall(member(general_description_category(General, Category), Terms),
           assertz(general_description_category(General, Category))).
load_classification(_).
