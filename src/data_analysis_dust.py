from utility.Configure import Configure
from utility.SQLiteSource import SQLiteSource
from sklearn.preprocessing import StandardScaler
from uitily_fun import *
import pandas as pd
import numpy as np
import datetime
import matplotlib.pyplot as plt

def pre_process_filter(df, dictFilterParameter=None):
    if dictFilterParameter is None:
        return df
    for key in dictFilterParameter:
        df = data_MaxMinPreProcess(df=df, Label=key, Min=dictFilterParameter[key][0], Max=dictFilterParameter[key][1])  
    return df

def pre_process_and_sum_to_mean(df, DownUpSample='1H', taglist=None):
    df_1 = df.copy().resample(DownUpSample).sum()
    df_2 = df.copy().resample(DownUpSample).mean()
    if taglist is not None:
        for tag_name in taglist:
            if tag_name in df_1.columns:
                df_1.drop(tag_name, axis='columns', inplace=True)
                df_1[tag_name] = df_2[tag_name]
    return df_1


if __name__ == "__main__":
    #=========================================================================================#
    ## ---- get data ----
    csvFile1 = r"C:\ITRI\APPL\FineTek\History_Table_0000.csv"
    csvFile2 = r"C:\ITRI\APPL\FineTek\History_Table_0124.csv"
    df1 = pd.read_csv(csvFile1)
    df2 = pd.read_csv(csvFile2)
    df = pd.concat([df1, df2], axis=0, ignore_index=True)
    df.index = pd.to_datetime(df["TimeStamp"])    
    df.drop("TimeStamp", axis=1, inplace=True)
    if True:
        df['group'] = -1
        dictDate = {'State_0': ['2021-11-16 00:00:00', '2022-01-30 00:00:00'],
                    'State_1': ['2021-10-15 00:00:00', '2021-11-01 00:00:00'],
                    'State_2': ['2021-11-11 00:00:00', '2021-11-25 00:00:00'], 
                    'State_3': ['2021-12-01 00:00:00', '2022-01-03 00:00:00'], 
                    'State_4': ['2022-01-18 00:00:00', '2022-01-30 00:00:00']}

        dictDate = {'State_0': ['2021-10-15 00:00:00', '2022-01-30 00:00:00'],
                    'State_1': ['2021-10-15 00:00:00', '2021-11-01 00:00:00'],
                    'State_2': ['2021-11-11 00:00:00', '2021-11-25 00:00:00'], 
                    'State_3': ['2021-12-01 00:00:00', '2022-01-03 00:00:00'], 
                    'State_4': ['2022-01-18 00:00:00', '2022-01-30 00:00:00']}
        for key in dictDate:
            if key == 'State_0':
                continue
            df.loc[dictDate[key][0]:dictDate[key][1]]['group'] = list(dictDate.keys()).index(key)
            pass

        pass

    ## ---- date filter ----
    date_choice = 0
    if date_choice == 0:
        # ALL data
        df_date = data_DatePreProcess(df, pd.to_datetime(dictDate['State_0'][0]), pd.to_datetime(dictDate['State_0'][1]))   
        value_list = [6, 30, 90, 180]
    elif date_choice == 1:
        # State 1
        df_date = data_DatePreProcess(df, pd.to_datetime(dictDate['State_1'][0]), pd.to_datetime(dictDate['State_1'][1]))   
        value_list = [6, 30, 60]
    elif date_choice == 2:
        # State 2
        df_date = data_DatePreProcess(df, pd.to_datetime(dictDate['State_2'][0]), pd.to_datetime(dictDate['State_2'][1]))  
        value_list = [6, 30, 90, 180]
    elif date_choice == 3:
        # State 3
        df_date = data_DatePreProcess(df, pd.to_datetime(dictDate['State_3'][0]), pd.to_datetime(dictDate['State_3'][1]))  
        value_list = [30, 90]
    elif date_choice == 4:
        # State 4
        df_date = data_DatePreProcess(df, pd.to_datetime(dictDate['State_4'][0]), pd.to_datetime(dictDate['State_4'][1]))  
        value_list = [150, 180]

    ## ---- tag filter ----
    tags = ["PFC_CURRENT_IN1",  "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_ACTION_TIME", "PFC_INTERVAL_TIME",
            "FT-M01.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot", "FT-M01.kWh"]
    tags = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_INTERVAL_TIME", "FT-M01.kW_tot", "FT-M02.kW_tot",  "FT-M03.kW_tot", "FT-M03.kWh"]
    #plotdf_multi(df_date[tags])
    #df_date[tags].to_csv("dataset.csv")

    ## ---- 將column變為one hot型式 ----
    if True:
        column_name = 'FT-M03.kW_tot'
        new_column_name = column_name+"_one_hot"
        df_date = pre_process_in_range_convert_to_one(df_date, column_name, 0.5, 100, new_column_name=new_column_name)
        tags = tags+[new_column_name]
        pass
    plotdf_multi(df_date[tags])

    #=========================================================================================#       
    ## ---- data pre-processing ----
    filter_choice = -1
    if filter_choice == 0:  # dust
        dictFilterParameter = {"FT-M03.kW_tot_one_hot": [0.1, 9999],    # 攪拌機
                               "FT-M02.kW_tot": [1.0, 9999],            # 集塵機                               
                               "PFC_CURRENT_IN1": [4.01, 9999]         # 粉塵濃度
                               }
    elif filter_choice == 1:  # power
        dictFilterParameter = {"FT-M01.kW_tot": [0.5, 9999],           # 空壓機
                               "PFC_CURRENT_IN1": [4.01, 9999]         # 粉塵濃度
                               }        
    else:
        dictFilterParameter = None
        pass
    df_date2 = pre_process_filter(df_date, dictFilterParameter)    
    plotdf_multi(df_date2[tags])

    process_choice = 0
    if process_choice == 0:   
        df_date3 = df_date2.resample('1D').mean()
    elif process_choice == 1:
        taglist = ["PFC_CURRENT_IN1", "PFC_INTERVAL_TIME", "group"]
        df_date3 = pre_process_and_sum_to_mean(df=df_date2, DownUpSample='1D', taglist=taglist)
    elif process_choice == 2:
        df_date3 = df_date2.resample('1D').max()
        pass        
    df_date3.to_csv("dataset.csv")
    plotdf_multi(df_date3[tags])
