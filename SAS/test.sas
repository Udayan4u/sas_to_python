/******************************************************************
 * Complex SAS Example: Nested Macros, Data-Driven Processing,
 * RETAIN/Arrays, and SQL Joins
 ******************************************************************/

/* 1. Define utility macro (called via %include later) */
%macro proc_stats(indata=, outdata=, var=);
    proc means data=&indata noprint;
        var &var;
        output out=&outdata mean=mean std=std;
    run;
%mend proc_stats;

/* 2. Main Macro with Conditional Logic and Nested Macro Calls */
%macro main_process(lib=, table_list=);
    %local i current_table;

    %do i = 1 %to %sysfunc(countw(&table_list));
        %let current_table = %scan(&table_list, &i);
        
        /* Example of %include for modularity (simulated here) */
        /* %include "/path/to/proc_stats.sas"; */

        /* Calling utility macro */
        %proc_stats(indata=&lib..&current_table, 
                    outdata=work.stats_&current_table, 
                    var=amount);

        /* 3. PROC SQL: Joins and Macro Variable Creation */
        proc sql noprint;
            create table work.final_&current_table as
            select a.*, b.mean as avg_amount
            from &lib..&current_table a
            left join work.stats_&current_table b
            on 1=1;                
            
            /* Dynamically create a macro variable based on data */
            select count(*) into :row_count
            from work.final_&current_table
            where amount > 0;
        quit;

        %put NOTE: Table &current_table processed with &row_count active rows.;
    %end;
%mend main_process;

/* 4. DATA Step: RETAIN and Arrays for Complex Logic */
data work.complex_analysis;
    set sashelp.prdsale;
    retain running_total 0;
    
    /* Array to handle multiple columns */
    array prod_sales{4} actual predict forecasted_actual forecast;
    
    /* Calculate running total for specific region */
    if region = 'EAST' then running_total + actual;

    /* Complex logical processing */
    do i = 1 to dim(prod_sales);
        if prod_sales{i} < 0 then prod_sales{i} = 0;
    end;
    drop i;
run;

/* Example Call */
%main_process(lib=sashelp, table_list=shoes prdsale);

