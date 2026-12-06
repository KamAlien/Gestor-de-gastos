:- encoding(utf8).
:- ensure_loaded(persistence_categories).
:- ensure_loaded(persistence_expenses).
:- ensure_loaded(persistence_incomes).
:- ensure_loaded(persistence_saving_percent).
:- ensure_loaded(persistence_savings_accounts).
:- ensure_loaded(persistence_savings_adjustments).
:- ensure_loaded(persistence_transfer).
:- ensure_loaded(persistence_classification).
:- ensure_loaded(persistence_learned_rules).
:- ensure_loaded(persistence_user).

load_all_data:-
    load_categories,
    load_classification,
    load_learned_rules,
    load_expenses,
    load_incomes,
    load_savings_accounts,
    load_savings_percents,
    load_transfers,
    load_savings_adjustments,
    load_user.

save_all_data:-
    save_categories,
    save_learned_rules,
    save_expenses,
    save_incomes,
    save_savings_accounts,
    save_savings_percents,
    save_transfers,
    save_savings_adjustments,
    save_classification,
    save_user.