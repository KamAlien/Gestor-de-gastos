:- encoding(utf8).
%=========================================================================================
% GUARDAR Y CARGAR LAS TRANSFERENCIAS ENTRE CUENTAS DE AHORRO
% transfer_money(Year, Month, Day, From_category, From_subcategory, To_category, To_subcategory, Amount)
%=========================================================================================
:- ensure_loaded('../../datos').
:- ensure_loaded(persistence_common).

:- dynamic transfers_file/1.
transfers_file('data/transfers.pl').

save_transfers:-
    transfers_file(File),
    save_transfers(File).

save_transfers(File):-
    ensure_parent_directory(File),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        forall(transfer_money(Year, Month, Day, From_category, From_subcategory, To_category, To_subcategory, Amount),
               portray_clause(Stream, transfer_money(Year, Month, Day, From_category, From_subcategory,
                                                     To_category, To_subcategory, Amount))),
        close(Stream)).

load_transfers:-
    transfers_file(File),
    load_transfers(File).

load_transfers(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
        close(Stream)),
    retractall(transfer_money(_, _, _, _, _, _, _, _)),
    forall(member(transfer_money(Year, Month, Day, From_category, From_subcategory,
                                 To_category, To_subcategory, Amount), Terms),
           assertz(transfer_money(Year, Month, Day, From_category, From_subcategory,
                                  To_category, To_subcategory, Amount))).
load_transfers(_).
