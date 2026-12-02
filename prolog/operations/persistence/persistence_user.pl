:- encoding(utf8).
:- ensure_loaded('../../user_data').
:- ensure_loaded(persistence_common).

:- dynamic user_file/1.
user_file('data/user.pl').

save_user:-
    user_file(File),
    save_user(File).

save_user(File):-
    file_directory_name(File, Dir),
    make_directory_path(Dir),
    setup_call_cleanup(
        open(File, write, Stream, [encoding(utf8)]),
        forall(user(Name, Age, Email), portray_clause(Stream, user(Name, Age, Email))),
    close(Stream)).

load_user:-
    user_file(File),
    load_user(File).

load_user(File):-
    exists_file(File), !,
    setup_call_cleanup(
        open(File, read, Stream, [encoding(utf8)]),
        read_terms(Stream, Terms),
    close(Stream)),
    retractall(user(_, _, _)),
    forall((member(user(N, A, E), Terms) ), assertz(user(N, A, E))).

load_user(_).