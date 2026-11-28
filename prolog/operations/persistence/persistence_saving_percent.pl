:- encoding(utf8).
%=========================================================================================
% GUARDAR Y CARGAR EL HISTORIAL DE PORCENTAJES DE LAS CUENTAS DE AHORRO
% savings_account_percent(Year, Month, Day, Category, Subcategory, Percent)
%=========================================================================================
:- ensure_loaded('../../datos').
:- ensure_loaded(persistence_common).

:- dynamic savings_percents_file/1.
savings_percents_file('data/savings_percents.pl').

save_savings_percents:-
    savings_percents_file(File),
    save_savings_percents(File).

save_savings_percents(File):-
    ensure_parent_directory(File),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        forall(savings_account_percent(Year, Month, Day, Category, Subcategory, Percent),
               portray_clause(Stream, savings_account_percent(Year, Month, Day, Category, Subcategory, Percent))),
        close(Stream)).

load_savings_percents:-
    savings_percents_file(File),
    load_savings_percents(File).

load_savings_percents(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
        close(Stream)),
    retractall(savings_account_percent(_, _, _, _, _, _)),
    forall(member(savings_account_percent(Year, Month, Day, Category, Subcategory, Percent), Terms),
           assertz(savings_account_percent(Year, Month, Day, Category, Subcategory, Percent))).
load_savings_percents(_).
