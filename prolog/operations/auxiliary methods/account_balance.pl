%============================================================================================================================================================
% SAVINGS ACCOUNT BALANCE, BY TIME RANGES
% A range starts at a percentage and applies until the next range begins
%============================================================================================================================================================

:- ensure_loaded('../../datos').
:- ensure_loaded('list_auxiliaries_methods').
:- ensure_loaded('../savings').

%============================================================================================================================================================
% REPRESENT A MONTH AS ONE NUMBER SO COMPARING DATES BECOMES COMPARING NUMBERS
%============================================================================================================================================================

month_index(Year, Month, Index):-
    Index is Year * 12 + Month.


%============================================================================================================================================================
% SAVINGS BETWEEN TWO MONTHS: INCLUDES START, EXCLUDES END
%============================================================================================================================================================

saving_between(Start, End, Saving):-
    Last is End -1,
    findall(S, (between(Start, Last, Index),
                Year is (Index -1) // 12,
                Month is (Index - 1) mod 12 + 1,
                total_month_saving(Year, Month, S)
                ),
            Savings),
    sum_list(Savings, Saving).


%============================================================================================================================================================
% PERCENTAGE CHANGES FOR AN ACCOUNT UP TO A MONTH, SORTED BY DATE
%============================================================================================================================================================

account_changes(Category, Subcategory, Year, Month, Changes):-
    month_index(Year, Month, Last),
    findall(Start-Percent,
            (savings_account_percent( Y, M , _,Category, Subcategory, Percent),
            month_index(Y, M, Start),
            Start =< Last),
            Unsorted),
    keysort(Unsorted, Changes).


%============================================================================================================================================================
% TRAVERSE THE CHANGES. KEEP TRACK OF THE START AND THE PERCENTAGE OF THE CURRENT RANGE
% AND BUILD THE LIST OF WHAT WAS ASSIGNED TO THE ACCOUNT IN EACH RANGE
%============================================================================================================================================================

tramos_share(Changes, Start, Percent, End, Shares):-
    ( Changes == []
    -> 
    saving_between(Start, End, Saving),
    Share is Saving * Percent / 100,
    Shares = [Share]
    ;
    pop(Changes, Rest, Next_start-Next_percent),
    saving_between(Start, Next_start, Saving),
    Share is Saving * Percent / 100,
    tramos_share(Rest, Next_start, Next_percent, End, Rest_shares),
    Shares = [Share | Rest_shares]).


%============================================================================================================================================================
% ACCOUNT BALANCE FOR A MONTH: FAILS IF THE ACCOUNT DOES NOT EXIST
%===============================================================================================================================================================

savings_account_balance(Category, Subcategory, Year, Month, Balance):-
    once(savings_account_percent(_, _, _, Category, Subcategory, _)),
    account_changes(Category, Subcategory, Year, Month, Changes),
    month_index(Year, Month, Last),
    End is Last + 1,
    (Changes == []
    -> Share = 0
    ;
    pop(Changes, Rest, First_start-First_percent),
    tramos_share(Rest, First_start, First_percent, End, Shares),
    sum_list(Shares, Share)),
    net_transfers(Category, Subcategory, Last, Net),
    Balance is Share + Net.

net_transfers(Category, Subcategory, Last, Net):-
    findall(In_amount, (transfer_money(In_year, In_month, _, _, _, Category, Subcategory, In_amount),
    month_index(In_year, In_month, In_index), In_index =< Last),
    Received_list),
    findall(Out_amount, (transfer_money(Out_year, Out_month, _, Category, Subcategory, _, _, Out_amount),
    month_index(Out_year, Out_month, Out_index), Out_index =< Last), Sent_List),
    sum_list(Received_list, Received),
    sum_list(Sent_List, Sent),
    Net is Received - Sent.


%============================================================================================================================================================
% CALCULATE THE TOTAL PERCENTAGE; ANY REMAINDER STAYS IN THE GLOBAL ACCOUNT
%============================================================================================================================================================

sum_percent(Total_Percent):-
    findall(Percent, (savings_account(Category, _, _, Percent), Category \== global), List_Percent),
    sum_list(List_Percent, Total_Percent).