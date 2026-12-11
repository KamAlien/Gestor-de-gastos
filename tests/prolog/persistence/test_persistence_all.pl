:- encoding(utf8).
%=================================================================================================================
% TESTS DE GUARDAR Y CARGAR TODO (prolog/operations/persistence/persistence_all.pl)
% Correr desde la carpeta del proyecto:
%   swipl -g run_tests -t halt tests/prolog/operations/persistence/test_persistence_all.pl
%
% save_all_data y load_all_data escriben y leen VARIOS archivos de data/ (rutas relativas). Para no tocar
% nunca los datos reales, cada prueba se ejecuta DENTRO de una carpeta temporal (working_directory): asi
% 'data/...' apunta a la carpeta temporal. Ademas:
%   - antes de cada prueba se guarda una copia de todas las tablas y al terminar se devuelven tal cual;
%   - al final hay detectores de basura: la memoria y la carpeta data/ real no deben haber cambiado.
%=================================================================================================================
:- use_module(library(plunit)).
:- ensure_loaded('../../../../prolog/operations/persistence/persistence_all').

% ---- ayudas (fuera de las pruebas: dentro de ellas assertz/retractall actuarian sobre el modulo de la prueba) ----
:- dynamic tpa_backup/1, tpa_old_dir/1, tpa_temp_dir/1, tpa_initial/1, tpa_real_data/2.

tpa_tables([ categories(_, _, _),
             expenses(_, _, _, _, _, _, _),
             incomes(_, _, _, _, _, _),
             savings_adjustments(_, _, _, _),
             savings_account(_, _, _, _),
             savings_account_percent(_, _, _, _, _, _),
             transfer_money(_, _, _, _, _, _, _, _),
             user(_, _, _),
             learned_rule(_, _, _, _, _) ]).

% Todos los hechos de las tablas, ordenados (para comparar sin depender del orden)
tpa_snapshot(Sorted) :-
    tpa_tables(Tables),
    findall(Fact, ( member(Fact, Tables), call(Fact) ), Facts),
    msort(Facts, Sorted).

tpa_wipe :-
    tpa_tables(Tables),
    forall(member(Fact, Tables), retractall(Fact)).

tpa_restore(Facts) :-
    tpa_wipe,
    forall(member(F, Facts), assertz(F)).

% Datos de ejemplo: una fila de cada tabla, con tildes y ñ para comprobar el UTF-8
tpa_sample([ categories(necesidad, "Gastos básicos", 50),
             categories(deseo, "Gustos: café y ñoquis", 30),
             categories(ahorro, "Ahorro del mes", 20),
             categories(pendiente, "Sin clasificar", 0),
             expenses(2026, 3, 2, "Película ñandú", 200, necesidad, "cine"),
             incomes(2026, 3, 2, "Salario", 1000, salario),
             savings_adjustments(2026, 3, 5, 100),
             savings_account(global, "Cuenta de Ahorro global", "Cuenta global", 70),
             savings_account(deseo, "viajes", "Viajes en vacaciones", 30),
             savings_account_percent(2026, 3, 2, global, "Cuenta de Ahorro global", 70),
             savings_account_percent(2026, 3, 2, deseo, "viajes", 30),
             transfer_money(2026, 3, 2, global, "Cuenta de Ahorro global", deseo, "viajes", 10),
             user("Kamila Reinoso", 20, "k@x.com"),
             learned_rule("tamal", deseo, 2026, 12, 5) ]).

tpa_load_sample :-
    tpa_sample(Sample),
    tpa_restore(Sample).

tpa_sample_sorted(Sorted) :-
    tpa_sample(Sample),
    msort(Sample, Sorted).

% Fotografia de los archivos .pl de la carpeta data/ REAL (tamaño y fecha de cada uno)
tpa_data_fingerprint(Dir, Fingerprint) :-
    (   exists_directory(Dir)
    ->  directory_files(Dir, Names),
        findall(N-Size-Time,
                ( member(N, Names), file_name_extension(_, pl, N),
                  directory_file_path(Dir, N, Path),
                  size_file(Path, Size), time_file(Path, Time) ),
                Raw),
        msort(Raw, Fingerprint)
    ;   Fingerprint = missing ).

tpa_take_initial :-
    retractall(tpa_initial(_)),
    tpa_snapshot(S), assertz(tpa_initial(S)),
    retractall(tpa_real_data(_, _)),
    absolute_file_name(data, Dir),
    tpa_data_fingerprint(Dir, F), assertz(tpa_real_data(Dir, F)).

:- initialization(tpa_take_initial).

tpa_setup :-
    retractall(tpa_backup(_)),
    tpa_snapshot(S), forall(member(F, S), assertz(tpa_backup(F))),
    working_directory(Old, Old),
    retractall(tpa_old_dir(_)), assertz(tpa_old_dir(Old)),
    tmp_file(tpa, Temp),
    make_directory(Temp),
    retractall(tpa_temp_dir(_)), assertz(tpa_temp_dir(Temp)),
    working_directory(_, Temp).

tpa_cleanup :-
    forall(retract(tpa_old_dir(Old)), working_directory(_, Old)),
    forall(retract(tpa_temp_dir(Temp)), catch(delete_directory_and_contents(Temp), _, true)),
    findall(F, retract(tpa_backup(F)), Backup),
    tpa_restore(Backup).

% Escribe un archivo con el texto dado (para romperlo a proposito)
tpa_write_file(File, Text) :-
    setup_call_cleanup(open(File, write, S, [encoding(utf8)]), write(S, Text), close(S)).

tpa_add_extra_income :-
    assertz(incomes(2026, 4, 1, "Extra que no se guardo", 5, ingreso_extra)).

tpa_pl_files_in_data(Count) :-
    directory_files(data, Names),
    findall(N, ( member(N, Names), file_name_extension(_, pl, N) ), Pls),
    length(Pls, Count).

%--------------------------------------------------------------------------
% save_all_data/0
%--------------------------------------------------------------------------
:- begin_tests(all_save).

test(saves_without_failing, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data.

test(creates_the_data_folder_and_one_file_per_table, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    \+ exists_directory(data),
    save_all_data,
    exists_directory(data),
    tpa_pl_files_in_data(Count),
    Count >= 9.

test(the_categories_file_holds_prolog_facts, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    setup_call_cleanup(open('data/categories.pl', read, S, [encoding(utf8)]), read(S, First), close(S)),
    First = categories(_, _, _).

test(does_not_change_the_memory, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    tpa_snapshot(Before),
    save_all_data,
    tpa_snapshot(After),
    Before == After.

test(saving_twice_does_not_append, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    save_all_data,
    tpa_wipe,
    load_all_data,
    tpa_snapshot(After),
    tpa_sample_sorted(Sample),
    After == Sample.

test(writes_only_inside_the_current_folder, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    tpa_real_data(Dir, Before),
    save_all_data,
    tpa_data_fingerprint(Dir, After),
    Before == After.

:- end_tests(all_save).

%--------------------------------------------------------------------------
% load_all_data/0
%--------------------------------------------------------------------------
:- begin_tests(all_load).

test(save_then_load_restores_every_table, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    tpa_wipe,
    \+ user(_, _, _),
    load_all_data,
    tpa_snapshot(After),
    tpa_sample_sorted(Sample),
    After == Sample.

test(keeps_accents_and_enye, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    tpa_wipe,
    load_all_data,
    expenses(2026, 3, 2, "Película ñandú", 200, necesidad, "cine"),
    categories(deseo, "Gustos: café y ñoquis", 30).

test(loading_twice_does_not_duplicate, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    load_all_data,
    load_all_data,
    tpa_snapshot(After),
    tpa_sample_sorted(Sample),
    After == Sample.

test(replaces_what_was_in_memory, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    tpa_add_extra_income,
    incomes(2026, 4, 1, "Extra que no se guardo", _, _),
    load_all_data,
    \+ incomes(2026, 4, 1, "Extra que no se guardo", _, _).

test(without_files_it_succeeds_and_keeps_the_memory, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    \+ exists_directory(data),
    load_all_data,
    tpa_snapshot(After),
    tpa_sample_sorted(Sample),
    After == Sample.

test(a_broken_file_does_not_wipe_the_memory, [setup(tpa_setup), cleanup(tpa_cleanup)]) :-
    tpa_load_sample,
    save_all_data,
    tpa_write_file('data/categories.pl', "categories(necesidad, \"sin cerrar"),
    catch(load_all_data, _, true),
    findall(C, categories(C, _, _), Cs),
    msort(Cs, Sorted),
    Sorted == [ahorro, deseo, necesidad, pendiente].

:- end_tests(all_load).

%--------------------------------------------------------------------------
% detectores de basura: lo anterior no debe dejar nada cambiado
%--------------------------------------------------------------------------
:- begin_tests(all_no_garbage).

test(the_memory_is_as_it_was_at_the_start) :-
    tpa_initial(Initial),
    tpa_snapshot(Now),
    Now == Initial.

test(the_real_data_folder_is_untouched) :-
    tpa_real_data(Dir, Before),
    tpa_data_fingerprint(Dir, After),
    Before == After.

test(the_working_folder_was_restored) :-
    tpa_real_data(Dir, _),
    working_directory(Cwd, Cwd),
    directory_file_path(Cwd, data, Expected),
    absolute_file_name(Expected, Dir0),
    absolute_file_name(Dir, Dir1),
    Dir0 == Dir1.

:- end_tests(all_no_garbage).
