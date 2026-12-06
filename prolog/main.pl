:- ensure_loaded(datos).

% Operaciones
:- ensure_loaded('operations/categories').
:- ensure_loaded('operations/classification').
:- ensure_loaded('operations/expenses').
:- ensure_loaded('operations/income').
:- ensure_loaded('operations/savings_account').
:- ensure_loaded('operations/savings_adjustments').
:- ensure_loaded('operations/savings').
:- ensure_loaded('operations/user').
:- ensure_loaded('operations/savings_plan').
:- ensure_loaded('operations/classification_rules').


% Carga de datos
:- ensure_loaded('operations/persistence/persistence_all').
:- ensure_loaded('operations/persistence/persistence_categories').
:- ensure_loaded('operations/persistence/persistence_classification').
:- ensure_loaded('operations/persistence/persistence_common').
:- ensure_loaded('operations/persistence/persistence_expenses').
:- ensure_loaded('operations/persistence/persistence_incomes').
:- ensure_loaded('operations/persistence/persistence_saving_percent').
:- ensure_loaded('operations/persistence/persistence_savings_accounts').
:- ensure_loaded('operations/persistence/persistence_transfer').
:- ensure_loaded('operations/persistence/persistence_savings_adjustments').
:- ensure_loaded('operations/persistence/persistence_user').
:- ensure_loaded('operations/persistence/persistence_learned_rules').

% Alertas
:- ensure_loaded('alerts/alerts').