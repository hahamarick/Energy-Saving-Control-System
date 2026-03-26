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
    csvFile = "C:\ITRI\APPL\FineTek\History_Table1209.csv"
    df = pd.read_csv(csvFile)
    df.index = pd.to_datetime(df["TimeStamp"])
    df.drop("TimeStamp", axis=1, inplace=True)
    tags = ["PFC_CURRENT_IN1",  "PFC_CURRENT_IN2", "FT-M01.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot"]

    ## date filter
    #df_date = data_DatePreProcess(df, pd.to_datetime('2021-10-18 00:00:00'), pd.to_datetime('2021-12-10 00:00:00'))    
    df_date = data_DatePreProcess(df, pd.to_datetime('2021-11-16 00:00:00'), pd.to_datetime('2021-12-10 00:00:00'))    

    #=========================================================================================#
    tags = "FT-M01.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=tags, Max=18)
    plotX1(df=df_new, X1_Label=tags, Y1_Label="kW")    
    #df_new[Label].plot.hist(bins=200, alpha=0.8)

    tags = "PFC_WORK_MODE"
    plotX1(df=df_date, X1_Label=tags, Y1_Label="")    



    #### basic analysis
    tags = ["PFC_WORK_MODE", "PFC_INTERVAL_TIME"]
    df_new = df_date  
    plotX1X2(df=df_new, X1_Label=tags[0], X2_Label=tags[1])





   
    #### basic analysis
    tags = ["FT-M02.kW_tot", "FT-M03.kW_tot"]
    df_new = df_date  
    plotX1X2(df=df_new, X1_Label=tags[0], X2_Label=tags[1])




    tags = "FT-M01.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=tags, Min=-100)
    plotX1(df=df_new, X1_Label=tags, Y1_Label="kW")    
    #df_new[Label].plot.hist(bins=200, alpha=0.8)

    tags = "PFC_ACTION_TIME"
    plotX1(df=df_new, X1_Label=tags, Y1_Label="kW")     


    #### 吹氣間隔時間與濃度(盒鬚圖)
    df_new = df_date
    Label = "FT-M02.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_new, Label=Label, Min=1)
    plt.figure()
    sns.set(style="whitegrid")
    ax = sns.boxplot(x = "PFC_INTERVAL_TIME", y = "PFC_CURRENT_IN1", data = df_new, width=0.2, palette="Set3")
    #ax = sns.swarmplot(x = "PFC_INTERVAL_TIME", y = "PFC_CURRENT_IN1", data = df_new, color = "red")
    plt.show()

    ##### 吹氣間隔時間與空壓機
    df_new = df_date  
    Label = "FT-M01.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label, Min=1)
    plotX1X2(df=df_new, X1_Label="PFC_INTERVAL_TIME", X2_Label="FT-M01.kW_tot")
    
    df_new2 = df_new.resample('H').mean()
    plotX1X2(df=df_new2, X1_Label="PFC_INTERVAL_TIME", X2_Label="FT-M01.kW_tot")

    df_new2 = df_new.resample('D').mean()
    plotX1X2(df=df_new2, X1_Label="PFC_INTERVAL_TIME", X2_Label="FT-M01.kW_tot")


    ###### 空壓機與濃度
    df_new = df_date
    Label = "FT-M01.kWh"    
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kWh")  
    
    df_new2 = df_new.between_time("00:00:00", "00:00:59")
    df_new2 = df_new2.resample('T').mean()
    df_new2 = df_new2[df_new2[Label].notna()]
    df_new2_shift = df_new2.shift(periods=-1)
    day_power = df_new2_shift[Label].values - df_new2[Label].values
    df_new2[Label] = day_power    
    plotX1(df=df_new2, X1_Label=Label, Y1_Label="kWh") 
    plotX1X2(df=df_new2, X1_Label="PFC_INTERVAL_TIME", X2_Label="FT-M01.kWh")


    ##### 壓差趨勢
    df_new = df_date
    Label = "PFC_CURRENT_IN2"
    df_new = data_MaxMinPreProcess(df=df_new, Label=Label, Min=-1)   
    df_nwe = data_MaxMinPreProcess(df=df_new, Label="FT-M02.kW_tot", Min=1)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kPa") 
    df_new = df_new.resample('T').mean()
    plotX1X2(df=df_new, X1_Label="PFC_INTERVAL_TIME", X2_Label="PFC_CURRENT_IN2")
   

    #### 空壓機
    def SquareConvert(data, value=None):
        if value is None:
            return data
        
        for i in range(len(data)):
            data[i] = 1 if data[i] >= value else 0
        return data

    def abc():
        start_date = datetime.datetime.strptime("2021-10-02", '%Y-%m-%d')
        close_date = start_date + datetime.timedelta(hours=24)
        df_new.between_time(start_date, close_date)

    df_new = df_date
    Label = "FT-M01.kW_tot"
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kW")
    df_new[Label+"_square"] = SquareConvert(data=df_new[Label].copy().values, value=3)
    plotX1(df=df_new, X1_Label=Label+"_square", Y1_Label="")
    plotX1X2(df=df_new, X1_Label=Label, X2_Label=Label+"_square")
    

    ax1 = df_new.plot.scatter(x="FT-M02.kW_tot", y="PFC_CURRENT_IN2", c='DarkBlue')
    plt.show()


    df_new2 = df_new.resample('H').mean()
    plotX1X2(df=df_new2, X1_Label="PFC_WORK_POINT", X2_Label="FT-M01.kW_tot")

    Label = "PFC_WORK_POINT"
    plotX1(df=df_new, X1_Label=Label, Y1_Label="kWh")   


    tags = ["PFC_INTERVAL_TIME", "PFC_CURRENT_IN1"]
    tags = ["PFC_CURRENT_IN1",  "PFC_CURRENT_IN2", "FT-M01.kW_tot", "PFC_INTERVAL_TIME"]


    plotdf(df_new, t=None)
    
    ret = df_new.groupby("PFC_INTERVAL_TIME")
    x = ret.get_group(6)
    y = ret.get_group(30)
    z = ret.get_group(60)
    df_new = pd.DataFrame([x.values[:, 1], y.values[:, 1], z.values[:, 1]])



    ret = df_new2.groupby("PFC_INTERVAL_TIME").mean()
    ret.plot.box(title="Box Chart")
    plt.show()



    Label = "PFC_WORK_POINT"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="s")

    Label = "PFC_ACTION_TIME"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="ms")

    Label = "PFC_CURRENT_IN1"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label, Min=4.25)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="mA")

    Label = "FT-M02.kW_tot"
    df_new = data_MaxMinPreProcess(df=df_date, Label=Label, Min=2, Max=20)
    plotX1(df=df_new, X1_Label=Label, Y1_Label="mA")
    






   





    ret = df_new.groupby("PFC_INTERVAL_TIME")
    x = ret.get_group(6)
    y = ret.get_group(30)
    z = ret.get_group(60)





    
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

    ## plt dataframe
    if True:
        df_new = df_date.resample('1T').mean()
    else:
        df_new = df_date

    tags = ["PFC_WORK_POINT", "FT-M01.kW_tot"]
    df_new = df_new[tags]
    df_new = data_ZscorePrePorcess(df_new)    
    plotdf(df_new, t=None)

    ## plt corr
    corr = df_new.corr(method ='pearson')
    corr.style.background_gradient(cmap='coolwarm').set_precision(2)
    plt.figure()
    sns.heatmap(corr, annot=True)
    plt.show()

    #=========================================================================================#
    ## duration of time analysis
    def report_analysis(df_new, tags):
        df_new = df_new[tags]
        plotdf(df_new, t=None)

    df_date = data_DatePreProcess(df, pd.to_datetime('2021-10-02 00:00:00'), pd.to_datetime('2021-10-18 00:00:00')) 
    if True:
        df_new = df_date.resample('1T').mean()
    else:
        df_new = df_date
    
    tags = ["FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot"]
    report_analysis(df_new, tags)    
    
    tags = ["PFC_CURRENT_IN1", "PFC_WORK_POINT"]
    report_analysis(df_new, tags)    

    tags = ["FT-M01.kW_tot", "PFC_WORK_POINT"]
    report_analysis(df_new, tags)    

    tags = ["FT-M01.kW_tot", "FT-M02.kW_tot", "FT-M03.kW_tot", "FT-M04.kW_tot"]
    report_analysis(df_new, tags)    


