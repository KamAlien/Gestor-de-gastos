:- encoding(utf8).
%===============================================================================================================================================================================
% OPERACIONES DEL USUARIO
%===============================================================================================================================================================================
:- ensure_loaded(income).
:- ensure_loaded(expenses).
:- ensure_loaded(categories).
:- ensure_loaded('../datos').
:- ensure_loaded(classification).
:- ensure_loaded('savings_account').
:- ensure_loaded(savings_adjustments).
:- ensure_loaded('../rules/valid_user').
:- ensure_loaded('classification_rules').
:- ensure_loaded('../rules/savings_accounts').
:- ensure_loaded('persistence/persistence_user').
:- ensure_loaded('../rules/valid_register_operations').



%=============================================================================================================================================================================
% CREAR Y ACTUALIZAR UN USUARIO
%=============================================================================================================================================================================
create_user(Name, Age, Email):-
    valid_user(Name, Age, Email),
    cant_user(N),
    N == 0,
    assertz(user(Name, Age, Email)),
    save_user.

% ACTUALIZAR SUS DATOS
update_user( Name, Age, Email):-
    valid_user(Name, Age, Email),
    cant_user(1),
    retract(user(_, _, _)),
    assertz(user(Name, Age, Email)),
    save_user.

%=============================================================================================================================================================================
% OPERACIONES CREAR ELIMINAR Y ACTUALIZAR
%=============================================================================================================================================================================
% INGRESOS Y GASTOS:
register_incomes(Year, Month, Day, Description, Amount, Type):-
    create_incomes(Year, Month, Day, Description, Amount, Type).

delete_income(Year, Month, Day, Description, Amount, Type):-
    delete_incomes(Year, Month, Day, Description, Amount, Type).

register_expenses(Year, Month, Day, Description, Amount, Category, General_Description):-
    create_expenses(Year, Month, Day, Description, Amount, Category, General_Description).

delete_expenses(Year, Month, Day, Description, Amount, Category, General_Description):-
    delete_expense(Year, Month, Day, Description, Amount, Category, General_Description).

% CATEGORIAS
register_categories(Category, Description):-
    create_category(Category, Description).

update_categories(Old, New, New_Description):-
    update_category(Old, New, New_Description).

delete_categories(Category):-
    delete_category(Category).

suggest_category(Description, General_Description, Category):-
    classify_expense(Description, General_Description, Category).

change_percents_categories(List):-
    change_percents(List).

% CUENTAS DE AHORRO
register_saving_account( Year, Month, Day, Category, Subcategory, Description, Percent):-
    create_saving_account( Year, Month, Day, Category, Subcategory, Description, Percent).

update_saving_account(Year, Month, Day, Old_Category, Old_Subcategory, New_Category, New_Subcategory, New_Description, New_Percent):-
    update_savings_account(Year, Month, Day, Old_Category, Old_Subcategory, New_Category, New_Subcategory, New_Description, New_Percent).

delete_saving_account(Year, Month, Day, Category, Subcategory):-
    delete_savings_account(Year, Month, Day, Category, Subcategory).

create_transfer(Year, Month, Day, Category_Origin, Subcategory_Origin, Category_Destiny, Subcategory_Destiny, Amount):-
    save_transfer(Year, Month, Day, Category_Origin, Subcategory_Origin, Category_Destiny, Subcategory_Destiny, Amount).

% CAMBIOS EN LOS AHORROS
register_change_saving(Year, Month, Day, Amount):-
    change_saving(Year, Month, Day, Amount).

delete_change(Year, Month, Day, Amount):-
    delete_savings_adjustments(Year, Month, Day, Amount).

%===============================================================================================================================================================================
% METODOS AUXILIARES
%===============================================================================================================================================================================
% Solo puede haber a lo sumo un usuario
cant_user(N):-
    findall((Name, Age, Email), user(Name, Age, Email), List),
    length(List, N).

learn_rule(Hint, Category, Year, Month, Day):-
    create_learned_rule(Hint, Category, Year, Month, Day).

forget_rule(Word, Category):-
    delete_learned_rule(Word, Category).
