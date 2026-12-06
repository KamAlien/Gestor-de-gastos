:- encoding(utf8).
% Ayudas de los tests de reglas aprendidas. Van FUERA de begin_tests para que assertz/retractall
% creen y borren hechos globales (dentro de un test serian hechos locales del modulo del test).

lr_fixture:-
    lr_clean,
    retractall(categories(_, _, _)),
    assertz(categories(necesidad, "Gastos basicos", 50)),
    assertz(categories(deseo, "Gustos", 30)),
    assertz(categories(ahorro, "Ahorro", 20)).

% Quita todo lo aprendido (y su text_rule) para no dejar rastro entre tests
lr_clean:-
    forall(retract(learned_rule(Word, Category, _, _, _)),
           retractall(text_rule(Word, Category))).

lr_learn(Hint, Category):- create_learned_rule(Hint, Category, 2026, 12, 3).
