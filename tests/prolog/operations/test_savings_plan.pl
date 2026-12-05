:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded('../../../prolog/operations/savings_plan').
:- ensure_loaded('../../helpers_savings_plan').

% Solo se prueba savings_plan.pl. Las reglas de validacion (meta, meses, prioridades) se prueban en
% tests/prolog/rules/test_valid_savings_plan.pl.

:- begin_tests(savings_plan).

% ------------------------------------------------------------------ duracion: anios y meses -> meses
test(un_anio_son_doce_meses):-
    plan_duration_months(1, 0, Total),
    Total =:= 12.

test(solo_meses):-
    plan_duration_months(0, 6, Total),
    Total =:= 6.

test(anios_y_meses_juntos):-
    plan_duration_months(1, 3, Total),
    Total =:= 15.

test(duracion_vacia_no_da_total, [fail]):-
    plan_duration_months(0, 0, _).

% ------------------------------------------------------------------ calculos puros
test(necesario_al_mes):-
    plan_monthly_needed(1000, 3, Needed),
    sp_close(Needed, 333.33).

test(brecha_es_lo_que_falta):-
    plan_gap(333.33, 250, Gap),
    sp_close(Gap, 83.33).

test(brecha_cero_si_ya_ahorra_de_sobra):-
    plan_gap(200, 250, Gap),
    Gap =:= 0.

test(recorta_la_primera_y_deja_el_resto_en_cero):-
    plan_cuts(80, [item(deseo, 50, 250), item(necesidad, 10, 500)], Cuts, Remaining),
    Cuts = [cut(deseo, 250, 80, 125), cut(necesidad, 500, 0, 50)],
    Remaining =:= 0.

test(pasa_a_la_siguiente_si_la_primera_no_alcanza):-
    plan_cuts(200, [item(deseo, 50, 250), item(necesidad, 10, 500)], Cuts, Remaining),
    Cuts = [cut(deseo, 250, 125, 125), cut(necesidad, 500, 50, 50)],
    Remaining =:= 25.

test(sin_prioridades_no_se_recorta_nada):-
    plan_cuts(80, [], Cuts, Remaining),
    Cuts == [],
    Remaining =:= 80.

test(suma_lo_que_se_puede_recortar):-
    plan_total_available([cut(deseo, 250, 80, 125), cut(necesidad, 500, 0, 50)], Total),
    Total =:= 175.

% ------------------------------------------------------------------ estado del plan
test(estado_ya_llega):-
    plan_status(0, 0, 250, 175, 600, 3, Status, Extra),
    Status == already, Extra =:= 0.

test(estado_llega_recortando):-
    plan_status(80, 0, 250, 175, 1000, 3, Status, Extra),
    Status == with_cuts, Extra =:= 0.

test(estado_pide_meses_mas):-
    plan_status(250, 75, 250, 175, 1500, 3, Status, Extra),
    Status == more_months, Extra =:= 1.

test(meses_mas_nunca_es_menos_de_uno):-
    plan_status(50, 10, 333, 0.4, 1000, 3, Status, Extra),
    Status == more_months, Extra =:= 1.

test(estado_imposible_si_ni_recortando_ahorra):-
    plan_status(500, 500, -400, 10, 1000, 3, Status, Extra),
    Status == impossible, Extra =:= 0.

% ------------------------------------------------------------------ meses anteriores
test(mes_anterior_normal):-
    plan_previous_month(2026, 5, Year, Month),
    Year =:= 2026, Month =:= 4.

test(mes_anterior_de_enero_es_diciembre_del_anio_pasado):-
    plan_previous_month(2026, 1, Year, Month),
    Year =:= 2025, Month =:= 12.

test(los_tres_meses_anteriores_cruzan_el_anio):-
    plan_previous_months(2026, 2, 3, Months),
    Months == [2026-1, 2025-12, 2025-11].

% ------------------------------------------------------------------ meses que se promedian
test(promedia_los_tres_meses_anteriores, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_month(2026, 9, 1000, 400, 300),     % ahorra 300
    sp_month(2026, 10, 1000, 600, 250),    % ahorra 150
    sp_month(2026, 11, 1000, 500, 250),    % ahorra 250
    plan_window(2026, 12, Window),
    plan_average_saving(Window, Average),
    sp_close(Average, 233.33).

test(ignora_los_meses_sin_datos, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_month(2026, 10, 1000, 500, 250),
    sp_month(2026, 11, 1000, 500, 250),
    savings_plan_window_size(2026, 12, Size),
    Size =:= 2.

test(no_cuenta_el_mes_actual_si_hay_anteriores, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    sp_month(2026, 12, 1000, 1000, 0),
    plan_window(2026, 12, Window),
    msort(Window, [2026-9, 2026-10, 2026-11]).

test(usa_el_mes_actual_si_no_hay_anteriores, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_month(2026, 12, 1000, 500, 250),
    plan_window(2026, 12, [2026-12]).

test(el_mes_de_enero_mira_los_de_fin_de_ano, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_month(2026, 12, 1000, 500, 250),
    plan_window(2027, 1, [2026-12]).

test(sin_datos_la_ventana_esta_vacia, [setup(sp_fixture), cleanup(sp_clean)]):-
    plan_window(2026, 12, Window),
    Window == [].

test(los_ajustes_cuentan_en_lo_que_ahorra, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    sp_adjust(2026, 11, 10, -150),     % noviembre queda en 100
    plan_window(2026, 12, Window),
    plan_average_saving(Window, Average),
    sp_close(Average, 200).

test(promedia_el_gasto_de_una_categoria, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_month(2026, 9, 1000, 500, 300),
    sp_month(2026, 10, 1000, 500, 200),
    sp_month(2026, 11, 1000, 500, 100),
    plan_window(2026, 12, Window),
    plan_average_spending(deseo, Window, Average),
    sp_close(Average, 200).

% ------------------------------------------------------------------ el plan completo
test(ya_llega_a_la_meta, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    savings_plan(2026, 12, 600, 3, [deseo-50, necesidad-10], Needed, Average, Gap, Remaining, Status, Extra),
    sp_close(Needed, 200), sp_close(Average, 250),
    Gap =:= 0, Remaining =:= 0, Status == already, Extra =:= 0.

test(llega_recortando_deseo, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    savings_plan(2026, 12, 1000, 3, [deseo-50, necesidad-10], Needed, Average, Gap, Remaining, Status, Extra),
    sp_close(Needed, 333.33), sp_close(Average, 250), sp_close(Gap, 83.33),
    Remaining =:= 0, Status == with_cuts, Extra =:= 0,
    findall(C-K, savings_plan_cut(2026, 12, 1000, 3, [deseo-50, necesidad-10], C, _, K, _), Rows),
    Rows = [deseo-Cut_want, necesidad-Cut_need],
    sp_close(Cut_want, 83.33), Cut_need =:= 0.

test(el_orden_de_prioridad_cambia_el_resultado, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    findall(C-K, savings_plan_cut(2026, 12, 1000, 3, [necesidad-10, deseo-50], C, _, K, _), Rows),
    Rows = [necesidad-Cut_need, deseo-Cut_want],
    sp_close(Cut_need, 50), sp_close(Cut_want, 33.33).

test(pide_mas_meses_si_no_alcanza, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    % necesita 500 al mes; ahorra 250 y puede recortar 125 + 50 -> 425 al mes -> 4 meses (1 mas)
    savings_plan(2026, 12, 1500, 3, [deseo-50, necesidad-10], _, _, _, Remaining, Status, Extra),
    sp_close(Remaining, 75), Status == more_months, Extra =:= 1.

test(imposible_si_gasta_mas_de_lo_que_gana, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_month(2026, 9, 100, 400, 100),
    sp_month(2026, 10, 100, 400, 100),
    sp_month(2026, 11, 100, 400, 100),
    savings_plan(2026, 12, 1000, 3, [deseo-10], _, _, _, _, Status, Extra),
    Status == impossible, Extra =:= 0.

test(sin_datos_lo_dice, [setup(sp_fixture), cleanup(sp_clean)]):-
    savings_plan(2026, 12, 1000, 3, [deseo-50], Needed, Average, _, _, Status, _),
    sp_close(Needed, 333.33), Average =:= 0, Status == no_data.

test(plan_a_dos_anios_reparte_la_meta_en_24_meses, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    plan_duration_months(2, 0, Months),
    savings_plan(2026, 12, 2400, Months, [deseo-50], Needed, _, Gap, _, Status, _),
    sp_close(Needed, 100), Gap =:= 0, Status == already.

test(da_una_fila_por_categoria_en_el_orden_dado, [setup(sp_fixture), cleanup(sp_clean)]):-
    sp_three_months,
    findall(C, savings_plan_cut(2026, 12, 1000, 3, [necesidad-10, deseo-50], C, _, _, _), Cats),
    Cats == [necesidad, deseo].

:- end_tests(savings_plan).