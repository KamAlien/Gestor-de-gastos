:- encoding(utf8).
%=========================================================================================
% GUARDAR Y CARGAR CUENTAS DE AHORRO
%=========================================================================================
:- ensure_loaded('../../datos').
:- ensure_loaded(persistence_common).

:- dynamic savings_accounts_file/1.
savings_accounts_file('data/savings_accounts.pl').

save_savings_accounts:-
    savings_accounts_file(File),
    save_savings_accounts(File).

save_savings_accounts(File):-
    ensure_parent_directory(File),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        forall(savings_account(Category, Subcategory, Description, Percent),
               portray_clause(Stream, savings_account(Category, Subcategory, Description, Percent))),
        close(Stream)).

load_savings_accounts:-
    savings_accounts_file(File),
    load_savings_accounts(File).

load_savings_accounts(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
        close(Stream)),
    retractall(savings_account(_, _, _, _)),
    forall(member(savings_account(Category, Subcategory, Description, Percent), Terms),
           assertz(savings_account(Category, Subcategory, Description, Percent))).
load_savings_accounts(_).
