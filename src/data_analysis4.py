from utility.Configure import Configure
from utility.SQLiteSource import SQLiteSource
from sklearn.preprocessing import StandardScaler
from uitily_fun import *
import pandas as pd
import datetime

def pre_process(df_date):
    df_date = data_MaxMinPreProcess(df=df_date, Label="FT-M01.kW_tot", Min=1.0)
    df_date = data_MaxMinPreProcess(df=df_date, Label="PFC_CURRENT_IN1", Min=4.5)
    #df_date = data_MaxMinPreProcess(df=df_date, Label="PFC_WORK_POINT", Min=0.1)
    return df_date

def pre_process2(df_date):
    df_date1 = df_date.resample('1H').sum()
    df_date2 = df_date.resample('1H').mean()
    df_date1['PFC_INTERVAL_TIME'] = df_date2['PFC_INTERVAL_TIME']
    return df_date1

if __name__ == "__main__":
    #=========================================================================================#
    ## get data
    csvFile1 = r"C:\ITRI\APPL\FineTek\History_Table_0000.csv"
    csvFile2 = r"C:\ITRI\APPL\FineTek\History_Table_0105.csv"
    df1 = pd.read_csv(csvFile1)
    df2 = pd.read_csv(csvFile2)
    df = pd.concat([df1, df2], axis=0, ignore_index=True)
    df.index = pd.to_datetime(df["TimeStamp"])
    df.drop("TimeStamp", axis=1, inplace=True)
    ## date filter
    df_date = data_DatePreProcess(df, pd.to_datetime('2021-12-01 00:00:00'), pd.to_datetime('2022-01-30 00:00:00'))    
    ## tag filter
    tags = ["PFC_CURRENT_IN1",  "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_ACTION_TIME", "PFC_INTERVAL_TIME",
            "FT-M01.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot", "FT-M01.kWh"]
    tags = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_INTERVAL_TIME", "FT-M01.kW_tot", "FT-M03.kW_tot"]
    #df_date[tags].to_csv("dataset.csv")
    plotdf_multi(df_date[tags])
    #=========================================================================================#       
    ## data preprocessing
    df_date2 = pre_process(df_date)
    plotdf_multi(df_date2[tags])
    plotBox(df=df_date2, x_label="PFC_INTERVAL_TIME", y_label="PFC_CURRENT_IN1")  

    process_num = 0
    if process_num == 0:
        df_date2 = pre_process2(df_date)
        plotdf_multi(df_date2[tags])
        plotBox(df=df_date2, x_label="PFC_INTERVAL_TIME", y_label="PFC_CURRENT_IN1")       


        tag1 = 'PFC_CURRENT_IN1'
        tag2 = 'FT-M03.kW_tot'        
        df_date2['new_tag'] = df_date2[tag1].values / df_date2[tag2].values
        plotdf_multi(df_date2[tags+['new_tag']])
        plotBox(df=df_date2, x_label="PFC_INTERVAL_TIME", y_label="new_tag")  

        #df_date[tags].corr().to_csv('corr_org.csv')
        #df_date2 = df_date.resample('1T').sum()        
        #plotdf_multi(df_date2[tags])
        #df_date2[tags].corr().to_csv('corr_min.csv')
        #df_date2 = df_date.resample('1H').sum()        
        #plotdf_multi(df_date2[tags])
        #df_date2[tags].corr().to_csv('corr_hou.csv')
        #df_date2 = df_date.resample('1D').sum()
        #plotdf_multi(df_date2[tags])
        #df_date2[tags].corr().to_csv('corr_day.csv')
        pass
    else:        
        pass
    pass
    