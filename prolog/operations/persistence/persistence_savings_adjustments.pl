:- encoding(utf8).
%=========================================================================================
% GUARDAR Y CARGAR AJUSTES DE AHORRO
%=========================================================================================
:- ensure_loaded('../../datos').
:- ensure_loaded(persistence_common).

:- dynamic savings_adjustments_file/1.
savings_adjustments_file('data/savings_adjustments.pl').

save_savings_adjustments:-
    savings_adjustments_file(File),
    save_savings_adjustments(File).

save_savings_adjustments(File):-
    ensure_parent_directory(File),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        forall(savings_adjustments(Year, Month, Day, Amount),
               portray_clause(Stream, savings_adjustments(Year, Month, Day, Amount))),
        close(Stream)).

load_savings_adjustments:-
    savings_adjustments_file(File),
    load_savings_adjustments(File).

load_savings_adjustments(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
        close(Stream)),
    retractall(savings_adjustments(_, _, _, _)),
    forall(member(savings_adjustments(Year, Month, Day, Amount), Terms),
           assertz(savings_adjustments(Year, Month, Day, Amount))).
load_savings_adjustments(_).
