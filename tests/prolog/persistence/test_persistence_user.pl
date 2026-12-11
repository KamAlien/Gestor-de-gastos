:- encoding(utf8).
%=================================================================================================================================================
% TESTS DE LA PERSISTENCIA DEL USUARIO (prolog/operations/persistence/persistence_user.pl)
% Correr desde la carpeta del proyecto:
%   swipl -g run_tests -t halt tests/prolog/operations/test_persistence_user.pl
% Los tests NO tocan data/user.pl: usan archivos temporales y devuelven la memoria como estaba.
%=================================================================================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/operations/persistence/persistence_user').

% ---- ayudas (fuera de las pruebas) ----
:- dynamic pu_backup/1.

% Guarda el usuario que hubiera en memoria y deja la memoria vacia
pu_setup :-
    retractall(pu_backup(_)),
    forall(user(N, A, E), assertz(pu_backup(user(N, A, E)))),
    retractall(user(_, _, _)).

% Devuelve la memoria como estaba
pu_cleanup :-
    retractall(user(_, _, _)),
    forall(retract(pu_backup(U)), assertz(U)).

pu_add(N, A, E) :- assertz(user(N, A, E)).
pu_clear :- retractall(user(_, _, _)).

pu_tmp(File) :- tmp_file(pu_user, File).

pu_delete(File) :- ( exists_file(File) -> delete_file(File) ; true ).

% Lee los terminos de un archivo (para mirar que se escribio)
pu_read_file(File, Terms) :-
    setup_call_cleanup(open(File, read, S, [encoding(utf8)]), read_terms(S, Terms), close(S)).

%--------------------------------------------------------------------------
% save_user/1 : escribir el archivo
%--------------------------------------------------------------------------
:- begin_tests(persistence_user).

test(save_writes_the_user, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Kam", 20, "k@x.com"),
    save_user(F),
    pu_read_file(F, Terms),
    pu_delete(F),
    Terms == [user("Kam", 20, "k@x.com")].

test(save_without_user_writes_empty_file, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    save_user(F),
    pu_read_file(F, Terms),
    pu_delete(F),
    Terms == [].

test(save_overwrites_old_content, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Kam", 20, "k@x.com"),
    save_user(F),
    pu_clear,
    pu_add("Ana", 30, "a@x.com"),
    save_user(F),
    pu_read_file(F, Terms),
    pu_delete(F),
    Terms == [user("Ana", 30, "a@x.com")].

test(save_creates_missing_folder, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    tmp_file(pu_dir, Dir),
    atom_concat(Dir, '/sub/user.pl', F),
    pu_add("Kam", 20, "k@x.com"),
    save_user(F),
    exists_file(F),
    delete_file(F),
    atom_concat(Dir, '/sub', Sub), delete_directory(Sub), delete_directory(Dir).

test(save_does_not_change_memory, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Kam", 20, "k@x.com"),
    save_user(F),
    pu_delete(F),
    findall(x, user(_, _, _), L),
    length(L, 1),
    user("Kam", 20, "k@x.com").

%--------------------------------------------------------------------------
% load_user/1 : leer el archivo
%--------------------------------------------------------------------------
test(roundtrip_save_then_load, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Kam", 20, "k@x.com"),
    save_user(F),
    pu_clear,
    load_user(F),
    pu_delete(F),
    findall(N-A-E, user(N, A, E), L),
    L == ["Kam"-20-"k@x.com"].

test(roundtrip_keeps_accents_and_symbols, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Kamila Peña", 21, "kami_ñ+1@correo.com"),
    save_user(F),
    pu_clear,
    load_user(F),
    pu_delete(F),
    user("Kamila Peña", 21, "kami_ñ+1@correo.com").

test(load_replaces_memory_with_file_content, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Ana", 30, "a@x.com"),
    save_user(F),
    pu_clear,
    pu_add("Kam", 20, "k@x.com"),
    load_user(F),
    pu_delete(F),
    findall(N, user(N, _, _), L),
    L == ["Ana"].

test(load_empty_file_leaves_no_user, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    save_user(F),
    pu_add("Kam", 20, "k@x.com"),
    load_user(F),
    pu_delete(F),
    \+ user(_, _, _).

test(load_missing_file_keeps_memory, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_delete(F),
    pu_add("Kam", 20, "k@x.com"),
    load_user(F),
    user("Kam", 20, "k@x.com").

test(load_twice_does_not_duplicate, [setup(pu_setup), cleanup(pu_cleanup)]) :-
    pu_tmp(F),
    pu_add("Kam", 20, "k@x.com"),
    save_user(F),
    load_user(F),
    load_user(F),
    pu_delete(F),
    findall(x, user(_, _, _), L),
    length(L, 1).

:- end_tests(persistence_user).
