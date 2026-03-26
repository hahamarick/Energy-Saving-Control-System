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
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-12-13 00:00:00'), pd.to_datetime('2022-01-30 00:00:00'))   
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-11 00:00:00'), pd.to_datetime('2022-01-30 00:00:00'))   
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
    tags = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_INTERVAL_TIME", "FT-M01.kW_tot", "FT-M02.kW_tot",  "FT-M03.kW_tot"]
    #plotdf_multi(df_date[tags])
    #df_date[['PFC_WORK_POINT', 'PFC_WORK_MODE', 'PFC_INTERVAL_TIME', 'group']].loc[df_date['PFC_WORK_MODE']==1].to_csv("dataset.csv")




    tags = ['PFC_WORK_POINT', 'PFC_WORK_MODE', 'PFC_INTERVAL_TIME', 'group'] 

    def countCal(group=1,
                 PFC_INTERVAL_TIME=30,
                 PFC_WORK_MODE=1,
                 PFC_WORK_POINT=1):
        global tags
        global df_date
        mask = (df_date['group'].values==group) & \
               (df_date['PFC_INTERVAL_TIME'].values==PFC_INTERVAL_TIME) & \
               (df_date['PFC_WORK_MODE'].values==PFC_WORK_MODE) & \
               (df_date['PFC_WORK_POINT'].values==PFC_WORK_POINT)
        df_count = df_date.loc[mask][tags].copy()
        df_count = df_count.resample('D').sum()
        df_count['PFC_INTERVAL_TIME_re'] = df_count['PFC_INTERVAL_TIME'] / (df_count['group'] / group)
        df_count['count'] = df_count['PFC_WORK_POINT'] / (df_count['PFC_INTERVAL_TIME_re'] / 6.0)    
        df_count.to_csv("count_%s_%s.csv"%(str(group), str(PFC_INTERVAL_TIME)))
        print(df_count.mean())
        return df_count
    
    df_count = countCal(group=3, PFC_INTERVAL_TIME=30)
    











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
    filter_choice = 1
    if filter_choice == 0:
        dictFilterParameter = {"FT-M03.kW_tot_one_hot":[0.1, 9999],
                               "PFC_WORK_POINT": [0.1, 9999]}
    elif filter_choice == 1:
        dictFilterParameter = {"PFC_CURRENT_IN1": [4.01, 9999],
                               "PFC_CURRENT_IN2": [1.0, 9999],                                
                               "FT-M02.kW_tot":   [1.0, 9999],    
                               "PFC_WORK_POINT":  [0.1, 9999],
                               "FT-M03.kW_tot_one_hot":[0.1, 9999]}
        dictFilterParameter = {"PFC_CURRENT_IN1": [4.01, 9999],
                               "PFC_CURRENT_IN2": [1.0, 9999],                            
                               "FT-M02.kW_tot": [1.0, 9999],
                               "FT-M03.kW_tot_one_hot":[0.1, 9999]}
    elif filter_choice == 2:
        dictFilterParameter = {"PFC_CURRENT_IN1": [4.01, 9999],
                               "PFC_CURRENT_IN2": [1.0, 9999],     
                               "FT-M02.kW_tot": [1.0, 9999],
                               "FT-M03.kW_tot_one_hot":[0.1, 9999]}    
    else:
        dictFilterParameter = None
        pass
    df_date2 = pre_process_filter(df_date, dictFilterParameter)    
    plotdf_multi(df_date2[tags])
    plotBox(df=df_date2, x_label="PFC_INTERVAL_TIME", y_label="PFC_CURRENT_IN1")
    plotBox(df=df_date2, x_label="PFC_INTERVAL_TIME", y_label="PFC_CURRENT_IN2")

    if date_choice == 0:
        process_choice = 1
    else:
        process_choice = 0
        pass
    process_choice = 0
    if process_choice == 0:        
        taglist = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2", "PFC_INTERVAL_TIME", "FT-M02.kW_tot"]
        #df_date3 = pre_process_and_sum_to_mean(df=df_date2, DownUpSample='30T', taglist=taglist)
        #df_date3 = df_date2.resample('30T').mean()
        df_date3 = df_date2
        plotdf_multi(df_date3[tags])        
        plotBox(df=df_date3, x_label="PFC_INTERVAL_TIME", y_label="PFC_CURRENT_IN1")
        plotBox(df=df_date3, x_label="PFC_INTERVAL_TIME", y_label="PFC_CURRENT_IN2")
        #plotBubble(df=df_date3, x_label="PFC_INTERVAL_TIME", y_label="FT-M02.kW_tot", z_label="PFC_CURRENT_IN1", size=5)
        plotKDE(df=df_date3, label="PFC_CURRENT_IN1", dictLabel={'PFC_INTERVAL_TIME':value_list})
        plotKDE(df=df_date3, label="PFC_CURRENT_IN2", dictLabel={'PFC_INTERVAL_TIME':value_list})
        pass
    elif process_choice == 1:
        taglist = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2", "PFC_INTERVAL_TIME", "FT-M02.kW_tot", "group"]
        df_date3 = pre_process_and_sum_to_mean(df=df_date2, DownUpSample='30T', taglist=taglist)
        plotdf_multi(df_date3[tags])        
        df_date3 = df_date3.loc[df_date3['group'] > 0]
        plotGP4KDE(df=df_date3, label="PFC_CURRENT_IN1", group_tags=["PFC_INTERVAL_TIME", "group"])
        plotGP4KDE(df=df_date3, label="PFC_CURRENT_IN2", group_tags=["PFC_INTERVAL_TIME", "group"])
        pass
    else:        
        pass
    pass
    