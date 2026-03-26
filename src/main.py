from utility.Configure import Configure
from utility.Logger import Logger
from utility.MqttSource import MqttSource, MqttPublish
from utility.SQLiteSource import SQLiteSource
from utility.QueueSource import QueueSource
from utility.ControlSource import ControlSource
from utility.Util import jsonStrConvertjsonDict, mqttMsgConvertDataFrame, DataFrameConvert
import time 
import threading
import random
import pandas as pd

def MqttDataConsistList(TagLists, TagValues, datatype="FLOAT32", quality=192):
    data = [] 
    for TagList, TagValue in zip(TagLists, TagValues):
        data.append({
            "path": TagList,
            "datatype":datatype,
            "value": TagValue,
            "quality": quality
            })                               
    return data

def MqttPublishData(MqttPubMsg, data, topic, TimeStamp, command=None, ControlFrom=None):   
    MqttPubMsg.setMqttInfoData(data)
    MqttPubMsg.setMqttInfodata_num(len(data))
    MqttPubMsg.setMqttInfoFrom(topic)
    MqttPubMsg.setMqttInfotime(TimeStamp)     
    if command is not None and ControlFrom is not None:
        MqttPubMsg.setMqttInfocommand(command)
        MqttPubMsg.setMqttInfoFrom(ControlFrom)
    return MqttPubMsg   


## ---- 初始化設定，讀取config ----
config = Configure(XmlFileName=r'config.xml')

## ---- 創建mqtt資料列隊，生成一個queue隊列物件，用來接收訂閱資訊 ----
Q = QueueSource(config.Queue)

## ---- 創建mqtt物件與連線 ----
Mqtt = MqttSource(config.MqttConnection)

## ---- 創建資料庫連線物件 ----
SQLite = SQLiteSource(config.SQLite)

## ---- 創建mqtt public's message ----
MqttPubMsg = MqttPublish(config.MqttPublish)
ControlMqttPubMsg = MqttPublish(config.MqttPublish)

## ---- 創建控制物件 ----
Controller = ControlSource(config.ControlParameters, config.MqttPublish)
Controller.parameterdf = SQLite.getDataFrameFromSQL(tags=["GroupID", "Concentration_Min", "Concentration_Max", "Interval_time", "Action_time"],
                                                       tablename='Multi_Group_Setting2', 
                                                       whereStatement=None)  # 取得多組態控制資訊
ControlParameterOld = Controller.ControlParameter.copy()

## ---- 主流程開始 ----
isSubThreading = False
while config.RunFlag: 
    ## ---- check mqtt connection status ----
    if Mqtt.mqtt_connect_ret != 0:               
         ## ---- mqtt connection ----
        Mqtt.mqtt_disconnection()
        Mqtt.mqtt_connection(auth=True)
        if Mqtt.mqtt_connect_ret != 0:
            print("retry connect to mqtt broker after 5 second!".upper())
            time.sleep(5)
            Q.q.queue.clear()
            continue  
        else:
            print("mqtt connect success!".upper())  
            ## ---- create threading of subscribe ----
            if not isSubThreading:
                isSubThreading = True
                topic =  config.MqttConnection["MsgTopic"]
                ob1 = threading.Thread(target=Mqtt.mqtt_sub, args=(Mqtt.mqtt_client, topic), kwargs=dict(Q=Q))
                ob1.start()

    ## ---- check queue context ----
    if Q.q.empty():
        print("the queue is empty, waiting 1 second!".upper())
        time.sleep(1) # wait 1 second        
        continue
    else:
        ## ---- get mqtt message from Q ----
        mqtt_msg = Q.q.get()        

        ## ---- convert mqtt message ----
        mqtt_msg=jsonStrConvertjsonDict(mqtt_msg)   
        mqttdf = mqttMsgConvertDataFrame(mqtt_msg=mqtt_msg, topic="data")
        mqttdf.rename(columns={'path': 'tag'}, inplace=True)   
        mqttdf = DataFrameConvert(mqttdf)
        print(mqttdf) 
        if mqttdf is None or int(mqtt_msg["data_num"]) <= 6:
            continue

        ## ---- get control db data ----
        Controldf = SQLite.getDataFrameFromSQL(["ControlModel", "MultiGroupID"], "Control_Setting")

        ## ---- cal total power of system ----
        mqttdf['FT-M00.kW_tot']  = float(mqttdf['FT-M01.kW_tot']) + float(mqttdf['FT-M02.kW_tot']) + float(mqttdf['FT-M03.kW_tot']) + float(mqttdf['FT-M04.kW_tot'])
        mqttdf['FT-M00.kVA_tot'] = float(mqttdf['FT-M01.kVA_tot']) + float(mqttdf['FT-M02.kVA_tot']) + float(mqttdf['FT-M03.kVA_tot']) + float(mqttdf['FT-M04.kVA_tot'])
        mqttdf['FT-M00.kvar_tot'] = float(mqttdf['FT-M01.kvar_tot']) + float(mqttdf['FT-M02.kvar_tot']) + float(mqttdf['FT-M03.kvar_tot']) + float(mqttdf['FT-M04.kvar_tot'])
        mqttdf['FT-M00.kWh']     = float(mqttdf['FT-M01.kWh']) + float(mqttdf['FT-M02.kWh']) + float(mqttdf['FT-M03.kWh']) + float(mqttdf['FT-M04.kWh'])
        mqttdf['FT-M00.kVAh']    = float(mqttdf['FT-M01.kVAh']) + float(mqttdf['FT-M02.kVAh']) + float(mqttdf['FT-M03.kVAh']) + float(mqttdf['FT-M04.kVAh'])
        mqttdf['FT-M00.kvarh']    = float(mqttdf['FT-M01.kvarh']) + float(mqttdf['FT-M02.kvarh']) + float(mqttdf['FT-M03.kvarh']) + float(mqttdf['FT-M04.kvarh'])

        ## ---- performance index calculation ----
        mqttdf['PFC_Removal_Efficiency'] = 0.0
        mqttdf['PFC_Power_Efficiency'] = 0.0
        
        ## ---- publish performance result to mqtt broker ----
        topic = config.MqttConnection['MsgTopic']
        TagLists = ['PFC_Removal_Efficiency', 'PFC_Power_Efficiency', 'FT-M00.kW_tot', 'FT-M00.kVA_tot', 'FT-M00.kWh', 'FT-M00.kVAh']
        TagValues = [mqttdf[TagLists[i]][0] for i in range(len(TagLists))]               
        MqttPubMsg = MqttPublishData(MqttPubMsg,  
                                     data=MqttDataConsistList(TagLists, TagValues), 
                                     topic=topic, 
                                     TimeStamp=mqttdf['TimeStamp'][0])
        Mqtt.mqtt_pub(topic=topic, msg=MqttPubMsg.getMqttInfoString().replace("From", "from"))    

        ## ---- control process ----        
        if config.ControlParameters['ControlFlag']:   
            Controller.ControlStrategy = Controldf["ControlModel"].values
            ControlParameter = Controller.ControlProcess(mqttdf)
            #ControlParameter = Controller.ControlMultiGroupStrategy(mqttdf, Controller.parameterdf)
            ## ---- send control message to mqtt broker ----
            if Controller.ControlStatus:
                for key in ControlParameter.keys():        
                    if ControlParameter[key] is not None and ControlParameter[key] != ControlParameterOld[key]:                        
                        ControlMqttPubMsg = MqttPublishData(ControlMqttPubMsg, 
                                                            data={"path": key , "value": ControlParameter[key]},
                                                            topic=Controller.ControlTopic,
                                                            TimeStamp=mqttdf['TimeStamp'][0],
                                                            command="write_req", 
                                                            ControlFrom=Controller.ControlRespFrom)                     
                        Mqtt.mqtt_pub(topic=Controller.ControlTopic, msg=ControlMqttPubMsg.getMqttInfoString().replace("From", "from")) 
                        Controller.ControlMsgOutput(ControlTag=key, ControlValue=ControlParameter[key])
                        ControlParameterOld[key] = ControlParameter[key]
                        pass
                    pass
                ## ---- write control db ----
                Controldf["MultiGroupID"] = ControlParameter["MultiGroupID"]
                SQLite.updateToSQLFromDataFrame(Controldf, tablename='Control_Setting', whereStatementArray=None)
                pass
            pass
        else:            
            #if int(mqttdf["PFC_WORK_MODE"][0]) == 0:
            #    ## PFC_WORK_MODE
            #    ControlTag = "PFC_WORK_MODE"
            #    ControlValue = str(1)
            #    ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlFrom)                 
            #    ControlMsgOutput(ControlTag, ControlValue)
            pass            
      
        ## ---- data update to SQLite ----        
        mqttdf['ControlModel'] = float(Controldf["ControlModel"].values[0])
        mqttdf['MultiGroupID'] = float(Controldf["MultiGroupID"].values[0])
        SQLite.updateToSQLFromDataFrame(mqttdf, tablename='RealTime_Viewer', whereStatementArray=None)

        ## ---- data stroge to SQLite ----
        SQLite.writeToSQLFromDataFrame(mqttdf, tablename='History_Table')

        ## ---- waitting ----
        time.sleep(config.SleepTime)   
        pass
