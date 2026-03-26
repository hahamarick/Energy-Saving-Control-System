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

def ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlFrom):
    Controldata = {"path": ControlTag, "value": ControlValue}        
    ControlMqttPubMsg.setMqttInfoData(Controldata)
    ControlMqttPubMsg.setMqttInfocommand("write_req")
    ControlMqttPubMsg.setMqttInfotime(mqttdf['TimeStamp'][0])
    ControlMqttPubMsg.setMqttInfoFrom(ControlFrom)
    Mqtt.mqtt_pub(topic=Controltopic, msg=ControlMqttPubMsg.getMqttInfoString().replace("From", "from"))

## 初始化設定，讀取config 
config = Configure(XmlFileName=r'config.xml')

## 創建mqtt資料列隊，生成一個queue隊列物件，用來接收訂閱資訊
Q = QueueSource(config.Queue)

## 創建mqtt物件與連線 
Mqtt = MqttSource(config.MqttConnection)

## 創建資料庫連線物件 
SQLite = SQLiteSource(config.SQLite)

## 創建MqttPublish
MqttPubMsg = MqttPublish(config.MqttPublish)
ControlMqttPubMsg = MqttPublish(config.MqttPublish)


## 主程式開始
isSubThreading = False
ControlStop = True
ControlCount = 0
Controltopic = config.ControlParameters['ControlTopic']
ControlFrom = config.ControlParameters['ControlRespFrom']
while config.RunFlag: 
    ## check mqtt connection status
    if Mqtt.mqtt_connect_ret != 0:               
         ## mqtt connection
        Mqtt.mqtt_disconnection()
        Mqtt.mqtt_connection(auth=True)
        if Mqtt.mqtt_connect_ret != 0:
            print("retry connect to mqtt broker after 5 second!".upper())
            time.sleep(5)
            Q.q.queue.clear()
            continue  
        else:
            print("mqtt connect success!".upper())  
            ## create threading of subscribe
            if not isSubThreading:
                isSubThreading = True
                topic =  config.MqttConnection["MsgTopic"]
                ob1 = threading.Thread(target=Mqtt.mqtt_sub, args=(Mqtt.mqtt_client, topic), kwargs=dict(Q=Q))
                ob1.start()
        ## initial setting parameter
        ControlCount = 0

    try:
        ## check queue context
        if Q.q.empty():
            print("the queue is empty, waiting 1 second!".upper())
            time.sleep(1) # wait 1 second        
            continue
        else:
            ## get mqtt message from Q
            mqtt_msg = Q.q.get()        

            ## convert mqtt message        
            mqtt_msg=jsonStrConvertjsonDict(mqtt_msg)   
            mqttdf = mqttMsgConvertDataFrame(mqtt_msg=mqtt_msg, topic="data")
            mqttdf.rename(columns={'path': 'tag'}, inplace=True)   
            mqttdf = DataFrameConvert(mqttdf)
            print(mqttdf) 
            if mqttdf is None or int(mqtt_msg["data_num"]) <= 2:
                continue
            
            ## cal total power of system
            mqttdf['FT-M00.kW_tot']  = float(mqttdf['FT-M01.kW_tot']) + float(mqttdf['FT-M02.kW_tot']) + float(mqttdf['FT-M03.kW_tot']) + float(mqttdf['FT-M04.kW_tot'])
            mqttdf['FT-M00.kVA_tot'] = float(mqttdf['FT-M01.kVA_tot']) + float(mqttdf['FT-M02.kVA_tot']) + float(mqttdf['FT-M03.kVA_tot']) + float(mqttdf['FT-M04.kVA_tot'])
            mqttdf['FT-M00.kvar_tot'] = float(mqttdf['FT-M01.kvar_tot']) + float(mqttdf['FT-M02.kvar_tot']) + float(mqttdf['FT-M03.kvar_tot']) + float(mqttdf['FT-M04.kvar_tot'])
            mqttdf['FT-M00.kWh']     = float(mqttdf['FT-M01.kWh']) + float(mqttdf['FT-M02.kWh']) + float(mqttdf['FT-M03.kVA_tot']) + float(mqttdf['FT-M04.kWh'])
            mqttdf['FT-M00.kVAh']    = float(mqttdf['FT-M01.kVAh']) + float(mqttdf['FT-M02.kVAh']) + float(mqttdf['FT-M03.kVAh']) + float(mqttdf['FT-M04.kVAh'])
            mqttdf['FT-M00.kvarh']    = float(mqttdf['FT-M01.kvarh']) + float(mqttdf['FT-M02.kvarh']) + float(mqttdf['FT-M03.kvarh']) + float(mqttdf['FT-M04.kvarh'])
            mqttdf['ControlModel'] = float(1)
            mqttdf['MultiGroupID'] = float(0)
            
            ## performance index calculation
            mqttdf['PFC_Removal_Efficiency'] = 0.0
            mqttdf['PFC_Power_Efficiency'] = 0.0
            
            ## publish performance result to mqtt broker
            topic = config.MqttConnection['MsgTopic']
            TagLists = ['PFC_Removal_Efficiency', 'PFC_Power_Efficiency']
            TagValues = [mqttdf['PFC_Removal_Efficiency'][0], mqttdf['PFC_Power_Efficiency'][0]]
            data = MqttDataConsistList(TagLists, TagValues)                
            MqttPubMsg.setMqttInfoData(data)
            MqttPubMsg.setMqttInfodata_num(len(data))
            MqttPubMsg.setMqttInfoFrom(topic)
            MqttPubMsg.setMqttInfotime(mqttdf['TimeStamp'][0])        
            Mqtt.mqtt_pub(topic=topic, msg=MqttPubMsg.getMqttInfoString().replace("From", "from"))

            ## control strategy
            if config.ControlParameters['ControlFlag']:                
                if ControlCount >= config.ControlParameters['ControlCountLimit']:            
                    if float(mqttdf[config.ControlParameters['ControlObject']][0]) >= config.ControlParameters['ControlObjectLimitValue']:  
                        ## PFC_WORK_MODE
                        ControlTag = "PFC_WORK_MODE"
                        ControlValue = str(1)
                        ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlFrom)                        
                        ## PFC_INTERVAL_TIME
                        ControlTag = "PFC_INTERVAL_TIME"
                        ControlValue = config.ControlParameters['PFC_INTERVAL_TIME']
                        ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlFrom) 
                        ## PFC_ACTION_TIME
                        ControlTag = "PFC_ACTION_TIME"
                        ControlValue = config.ControlParameters['PFC_ACTION_TIME']
                        ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlFrom)
                        print("=============================================================")
                        print("Control done".upper())
                        print("=============================================================")
                        ControlCount = 0   
                        ControlStop = True
                else:
                    ControlCount += 1 

            # if ControlStop and not(float(mqttdf[config.ControlParameters['ControlObject']][0]) >= config.ControlParameters['ControlObjectLimitValue']):
                # if int(mqttdf["PFC_WORK_MODE"][0]) == 1:
                    # ## PFC_WORK_MODE
                    # ControlTag = "PFC_WORK_MODE"
                    # ControlValue = str(0)
                    # ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlFrom)    
                    # ControlStop = False
                    # print("=============================================================")
                    # print("Control stop".upper())
                    # print("=============================================================")
                       
            ## data update to SQLite        
            SQLite.updateToSQLFromDataFrame(mqttdf, tablename='RealTime_Viewer', whereStatementArray=None)

            ## data stroge to SQLite
            SQLite.writeToSQLFromDataFrame(mqttdf, tablename='History_Table')

            ## waitting
            time.sleep(config.SleepTime)   
    except:
        print("Something wrong".upper())
        time.sleep(config.SleepTime)

