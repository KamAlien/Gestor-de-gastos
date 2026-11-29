:- encoding(utf8).
:- ensure_loaded(persistence_categories).
:- ensure_loaded(persistence_expenses).
:- ensure_loaded(persistence_incomes).
:- ensure_loaded(persistence_classification).

load_all_data:-
    load_categories,
    load_expenses,
    load_incomes,
    load_classification.

save_all_data:-
    save_categories,
    save_expenses,
    save_incomes,
    save_classification.