%=========================================================================================================================
% AUXILIARY METHODS
%=========================================================================================================================
:- ensure_loaded('../../datos').
:- ensure_loaded('../../types/types_categories').


%=================================================================================================================================================================================================================================================================================================================================
% VALIDATE PARAMETERS
%=================================================================================================================================================================================================================================================================================================================================
arguments_rules(Category, Subcategory, Description, Percent):-
    string(Description),
    categories(Category, _, _),
    string(Subcategory),
    number(Percent),
    Subcategory \== "",
    Subcategory \== "Cuenta de Ahorro global",
    Description \== "",
    Description \== "Es una cuenta de ahorro global, no responde a ningun tipo de categorias, sino mas bien, el porcentaje del ahorro del mes que se define para esta cuenta es el sobrante de la suma de las cuentas de ahorro. Esta cuenta no se podra eliminar o actualizar.",
    Percent >= 0.


%=================================================================================================================================================================================================================================================================================================================================
% GET A SAVINGS ACCOUNT AND CHECK WHETHER IT EXISTS
%=================================================================================================================================================================================================================================================================================================================================

get_saving_account(Category, Subcategory, Saving_account):-
    findall((Category, Subcategory, Percent), savings_account(Category, Subcategory, _, Percent), Saving_account).

not_exist_sb(List):-
    length(List, N),
    N == 0.

exist_sb(List):-
    length(List, N),
    N == 1.

%===========================================================================================================================
% CALCULATES THE SUM OF THE SAVINGS ACCOUNT PERCENTAGES FOR A NEW ACCOUNT
%===========================================================================================================================
sum_savings_account_percent(Percent, Total_percents):-
    findall(Percents, (savings_account(Category , _, _, Percents), Category \== global), List_percent),
    sum_list(List_percent, Total_percent),
    Is_valid is Total_percent + Percent,
    Is_valid =< 100,
    Total_percents = Is_valid.

%===========================================================================================================================
% THE NEW NAME IS VALID IF IT IS THE SAME AS BEFORE OR IF IT DOES NOT EXIST YET
%===========================================================================================================================
new_name_is_free(Old_Category, Old_Subcategory, New_Category, New_Subcategory):-
    (   Old_Category == New_Category,
        Old_Subcategory == New_Subcategory
    -> true
    ;   get_saving_account(New_Category, New_Subcategory, New_account),
    not_exist_sb(New_account)
).

%===========================================================================================================================
% UPDATE METHOD. CHECKS WHETHER THE PERCENTAGES ARE DIFFERENT; IF SO, CALCULATES WHETHER IT IS VALID.
%===========================================================================================================================
diferent_is_valid(New_Percent, Old_Percent):-
    New_Percent =\= Old_Percent, !,
    Percent is New_Percent - Old_Percent,
    sum_savings_account_percent(Percent, _).

diferent_is_valid(New_Percent, Old_Percent):-
    New_Percent =:= Old_Percent.