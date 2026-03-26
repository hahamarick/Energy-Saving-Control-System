from utility.Configure import Configure
from utility.SQLiteSource import SQLiteSource
from sklearn.preprocessing import StandardScaler
import pandas as pd
import datetime
import matplotlib.pyplot as plt
import seaborn as sns

if False:
    ## 初始化設定，讀取config 
    config = Configure(XmlFileName=r'config.xml')
    SQLite = SQLiteSource(config.SQLite)

    tags = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2"]
    tablename = "History_Table"
    df = SQLite.getDataFrameFromSQL(tags, tablename)
    print(df)

def plotX1(df=None, X1_Label=None, Y1_Label=None):
    if df is None:
        print("Datafrom has no data")
        return None

    if X1_Label is None :
        print("X1_Labelis None")
        return None  

    plt.figure()    
    plt.plot(df[X1_Label])
    plt.xlabel(X1_Label)
    if Y1_Label is not None:
        plt.ylabel(Y1_Label)
    plt.grid()
    plt.show()

def plotX1X2(df=None, X1_Label=None, X2_Label=None, Y1_Label=None, Y2_Label=None):
    if df is None:
        print("Datafrom has no data")
        return None

    if X1_Label is None or X2_Label is None:
        print("X1_Label or X2_Label is None")
        return None    

    fig = plt.figure()
    ax1 = fig.add_subplot(111)
    lns1  = ax1.plot(df[X1_Label], '-b', label=X1_Label)        
    ax2 = ax1.twinx()
    lns2 = ax2.plot(df[X2_Label], '-r', label=X2_Label)  
    
    lns = lns1 + lns2
    labs = [l.get_label() for l in lns]
    ax1.legend(lns, labs, loc=0)    
    #ax1.grid()
    ax1.set_xlabel("date")    
    if Y1_Label is not None:
        ax1.set_ylabel(Y1_Label)
    if Y2_Label is not None:
        ax2.set_ylabel(Y2_Label)
    plt.show()
    return 0

def plotdf(df, t=None):  
    count = 0
    for col in df.columns:
        if t is None:
            if count != 0:
                plt.plot(df[col], '--', label='Line ' + col)
            else:
                plt.plot(df[col], label='Line ' + col)
        else:
            plt.plot(t, df[col], label='Line ' + col)
        count += 1
    plt.legend()
    plt.show()
    return 0

def plotdf_multi(df):
    _ = df.plot(kind='line', subplots=True)
    plt.show()

def data_DatePreProcess(df=None, DateStart=None, DateEnd=None):
    if DateStart is None or DateEnd is None:
         print("DateStart or  DateEnd is None")
    mask = (df.index > DateStart) & (df.index <= DateEnd)
    return df.loc[mask]

def data_MaxMinPreProcess(df=None, Label=None, Min=None, Max=None):
    if df is None:
        print("Datafrom has no data")
    if Label is None:
        print("It's no fitler object")
    if Min is  None:
        Min = -99999
    if Max is None:
        Max = 99999
    
    mask = (df[Label].values >= Min) & (df[Label].values <= Max)
    return df.loc[mask]  

def data_ZscorePrePorcess(df):
   #z-score 函式 - sklearn version
    scale = StandardScaler() #z-scaler物件
    return pd.DataFrame(scale.fit_transform(df), columns=df.keys())

def date_analysis(df, DateStr=None, hours=24, tags=None):
    DateStart = pd.to_datetime(DateStr)
    DateEnd   = DateStart + datetime.timedelta(hours=hours)
    df_date = data_DatePreProcess(df, DateStart, DateEnd)

    ## PFC_CURRENT_IN1
    Label = "PFC_CURRENT_IN1"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")    
    ## PFC_CURRENT_IN2
    Label = "PFC_CURRENT_IN2"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label, Min=-2, Max=5)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")
    ## FT-M01.kW_tot
    Label = "FT-M01.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")    
    ## FT-M02.kW_tot
    Label = "FT-M02.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")
    ## FT-M03.kW_tot
    Label = "FT-M03.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")
    ## FT-M04.kW_tot
    Label = "FT-M04.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")

    ## plt df 
    if tags is None:
        tags = [ "PFC_CURRENT_IN1",  "PFC_CURRENT_IN2", "FT-M01.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot"]
    df_new = df_new[tags]
    plotdf(df_new, t=None)

    ## plt corr
    corr = df_new.corr(method ='pearson')
    corr.style.background_gradient(cmap='coolwarm').set_precision(2)
    plt.figure()
    sns.heatmap(corr, annot=True)
    plt.show()

    return df_date

if __name__ == "__main__":
    #=========================================================================================#
    ## get data
    csvFile = r"C:\ITRI\APPL\FineTek\History_Table_0105.csv"
    df = pd.read_csv(csvFile)
    df.index = pd.to_datetime(df["TimeStamp"])
    df.drop("TimeStamp", axis=1, inplace=True)
    ## date filter
    df_date = data_DatePreProcess(df, pd.to_datetime('2021-10-18 00:00:00'), pd.to_datetime('2022-01-31 00:00:00'))        
    df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-17 00:00:00'), pd.to_datetime('2022-01-01 00:00:00')) 
    ## tag filter
    tags = ["PFC_CURRENT_IN1",  "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_ACTION_TIME", "PFC_INTERVAL_TIME",
            "FT-M01.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot", "FT-M01.kWh"]    
    df_date[tags].to_csv("dataset.csv")    
    
    #=========================================================================================#
    if 0:
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-16 00:00:00'), pd.to_datetime('2021-11-17 00:00:00'))    # 30S 
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-17 11:00:00'), pd.to_datetime('2021-11-18 10:00:00'))    # 90S 
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-20 00:00:00'), pd.to_datetime('2021-11-21 00:00:00'))    # 180S 
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-29 00:00:00'), pd.to_datetime('2021-12-02 00:00:00'))    # Conditonal        
        #df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-16 00:00:00'), pd.to_datetime('2021-11-21 00:00:00')) 
        df_date = data_DatePreProcess(df, pd.to_datetime('2021-10-18 00:00:00'), pd.to_datetime('2021-11-21 00:00:00')) 
        pass
        if 0:           
            df = data_MaxMinPreProcess(df=df_date, Label="PFC_WORK_POINT", Min=0.5)  
            df = data_MaxMinPreProcess(df=df_date, Label="FT-M01.kW_tot", Min=1.0)  
            plotdf_multi(df[tags])

            gp_ret = df.groupby("PFC_INTERVAL_TIME")

            plt.figure()
            sns.set(style="whitegrid")
            ax = sns.boxplot(x = "PFC_INTERVAL_TIME", y = "FT-M01.kW_tot", data = df, width=0.2, palette="Set3")
            #ax = sns.swarmplot(x = "PFC_INTERVAL_TIME", y = "PFC_CURRENT_IN1", data = df_new, color = "red")
            plt.show() 
            pass
        else:
            df_new = data_MaxMinPreProcess(df=df_date, Label="PFC_CURRENT_IN1", Max=7) 
            plotX1(df=df_new, X1_Label="PFC_CURRENT_IN1", Y1_Label="") 

            df_new = df_date
            plotX1X2(df=df_new, X1_Label="PFC_CURRENT_IN1", X2_Label="PFC_WORK_POINT")
            pass
        pass
    else:
        tags = ["PFC_CURRENT_IN1", "PFC_CURRENT_IN2", "PFC_WORK_POINT", "PFC_WORK_MODE", "PFC_INTERVAL_TIME",
            "FT-M03.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot"]
        df_date = data_MaxMinPreProcess(df=df_date, Label="FT-M03.kW_tot", Min=1.0)
        plotdf_multi(df_date[tags])
        df_date[tags].corr().to_csv('corr_org.csv')
        df_date2 = df_date.resample('1T').sum()        
        plotdf_multi(df_date2[tags])
        df_date2[tags].corr().to_csv('corr_min.csv')
        df_date2 = df_date.resample('1H').sum()        
        plotdf_multi(df_date2[tags])
        df_date2[tags].corr().to_csv('corr_hou.csv')
        df_date2 = df_date.resample('1D').sum()
        plotdf_multi(df_date2[tags])
        df_date2[tags].corr().to_csv('corr_day.csv')
        
    #=========================================================================================#
    if 0:
        tags = "PFC_INTERVAL_TIME"    
        #df_new = data_MaxMinPreProcess(df=df_date, Label=tags, Max=18)
        plotX1(df=df_date, X1_Label=tags, Y1_Label="")    
    

        #plotdf(df=df_date[tags], t=None)


    