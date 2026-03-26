import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import seaborn as sns
sns.set_style("white")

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

def plotBox(df, x_label=None, y_label=None):    
    if x_label is None or y_label is None:
        print("label is None".upper())
    else:
        plt.figure()
        sns.set(style="whitegrid")
        ax = sns.boxplot(x=x_label, y=y_label, data=df, width=0.2, palette="Set3", showmeans=True)
        #ax = sns.swarmplot(x = "PFC_INTERVAL_TIME", y = "PFC_CURRENT_IN1", data = df_new, color = "red")
        plt.show() 

def plotBubble(df, x_label=None, y_label=None, z_label=None, size=100):
    if x_label is None or y_label is None or z_label is None:
        print("label is None".upper())
    else:
        plt.figure()
        plt.scatter(x=df[x_label], y=df[y_label], s=df[z_label]*size, c="red", alpha=0.4)
        plt.show()

def plotKDE(df, label="PFC_CURRENT_IN1", dictLabel={'PFC_INTERVAL_TIME':[6, 30, 60]}):
    # Draw Plot
    color = ["g", "dodgerblue", "orange", "blue", "red", "yellow", "g", "dodgerblue", "orange", "blue", "red", "yellow"]
    plt.figure()
    for key in dictLabel:
        for idx in range(len(dictLabel[key])):
            sns.kdeplot(df[label].loc[df[key]==dictLabel[key][idx]], shade=True, color=color[idx], alpha=.6, label=str(dictLabel[key][idx]))
        pass
    plt.legend()
    plt.show()

def plotGP4KDE(df, label="PFC_CURRENT_IN1", group_tags=["PFC_INTERVAL_TIME", "group"]):
    for tag in group_tags:
        df = df[df[tag].notna()]
        pass
    gpRes = df.groupby(group_tags).groups
    ## ---- plot kde plot ----
    plt.figure()    
    color = ["g", "dodgerblue", "orange", "blue", "red", "yellow", "g", "dodgerblue", "orange", "blue", "red", "yellow"]
    color_idx = 0
    threshold_num = 10
    for gp in gpRes:
        index = gpRes[gp].values
        if len(index) >= threshold_num:
            sns.kdeplot(data=df[label][index], shade=True, alpha=.6, label="InterTime=%s, State=%s"%(gp[0],gp[1]))
        color_idx += 1
        pass
    plt.legend()
    plt.show()
    pass

def pre_process_in_range_convert_to_one(df, column_name, min, max, new_column_name: str=None):
    index = np.logical_and(min <= df[column_name].values, 
                           df[column_name].values <= max)                            
    if new_column_name is None:
        df[column_name][index] = 1
        df[column_name][~index] = 0
        pass
    else:
        df[new_column_name] = df[column_name].copy()
        df[new_column_name][index] = 1
        df[new_column_name][~index] = 0
        pass
    return df
