:- encoding(utf8).
%=========================================================================================
% PRUEBAS DE prolog/rules/valid_register_operations.pl
% (supone: valid_day/3 valida fechas reales; income_type/1 e expenses_type/1 definen las categorias)
% Las pruebas de leap_year/1, days_in_month/3 y valid_day/3 estan en
% tests/prolog/rules/operations/test_date.pl, porque viven en rules/operations/date.pl.
%=========================================================================================
:- ensure_loaded('../../../prolog/rules/valid_register_operations').

%--------------------------------------------------------------------------
% general_validation/5 : lo comun a ingresos y gastos
%--------------------------------------------------------------------------
:- begin_tests(general_validation).

test(valid_data)                       :- general_validation(2026, 3, 9, "Cine", 50).
test(empty_description, [fail])        :- general_validation(2026, 3, 9, "", 50).
test(description_not_string, [fail])   :- general_validation(2026, 3, 9, cine, 50).
test(amount_as_string, [fail])         :- general_validation(2026, 3, 9, "Cine", "50").
test(amount_decimal, [fail])           :- general_validation(2026, 3, 9, "Cine", 2.5).
test(amount_negative, [fail])          :- general_validation(2026, 3, 9, "Cine", -1).
% Documenta la decision actual (Amount >= 0). Si cambias a > 0, cambia este test a [fail].
test(amount_zero)                      :- general_validation(2026, 3, 9, "Cine", 0).
test(year_as_string, [fail])           :- general_validation("2026", 3, 9, "Cine", 50).
test(month_as_text, [fail])            :- general_validation(2026, "marzo", 9, "Cine", 50).
test(day_as_text, [fail])              :- general_validation(2026, 3, "9", "Cine", 50).
test(impossible_date, [fail])          :- general_validation(2026, 2, 30, "Cine", 50).
test(leap_date_is_accepted, [nondet])  :- general_validation(2028, 2, 29, "Cine", 50).
test(feb_29_in_a_normal_year, [fail])  :- general_validation(2026, 2, 29, "Cine", 50).

:- end_tests(general_validation).

%--------------------------------------------------------------------------
% valid_incomes/6
%--------------------------------------------------------------------------
:- begin_tests(valid_incomes).

test(salario)                          :- valid_incomes(2026, 3, 2, "Salario", 1000, salario).
test(ingreso_extra)                    :- valid_incomes(2026, 3, 9, "Beca", 300, ingreso_extra).
test(unknown_type, [fail])             :- valid_incomes(2026, 3, 9, "Beca", 300, foo).
test(expense_type_not_allowed, [fail]) :- valid_incomes(2026, 3, 9, "Beca", 300, deseo).
test(bad_date, [fail])                 :- valid_incomes(2026, 4, 31, "Beca", 300, salario).
test(income_types, all(T == [salario, ingreso_extra])) :- income_type(T).

:- end_tests(valid_incomes).

%--------------------------------------------------------------------------
% valid_expenses/7
%--------------------------------------------------------------------------
:- begin_tests(valid_expenses).

test(necesidad)                        :- valid_expenses(2026, 3, 2, "Super mercado", 200, necesidad, "Super mercado").
test(deseo)                            :- valid_expenses(2026, 3, 3, "Restaurante", 500, deseo, "Restaurante").
test(unknown_type, [fail])             :- valid_expenses(2026, 3, 9, "Cine", 50, foo, "foo").
test(income_type_not_allowed, [fail])  :- valid_expenses(2026, 3, 9, "Cine", 50, salario, "Aguacate").
test(bad_date, [fail])                 :- valid_expenses(2026, 2, 29, "Cine", 50, deseo, "Cine").
test(leap_date, [nondet])              :- valid_expenses(2028, 2, 29, "Cine", 50, deseo, "Cine").
test(expense_types, all(T == [necesidad, deseo])) :- expenses_type(T).

:- end_tests(valid_expenses).
