from utility.Logger import Logger
from utility.MqttSource import MqttSource, MqttPublish
from utility.SQLiteSource import SQLiteSource
import numpy as np
import json
import datetime

class ControlSource(object):
    def __init__(self, Controlconfig,  MqttPublishconfig):
        self.ControlFlag = Controlconfig['ControlFlag']
        self.ControlObject = Controlconfig['ControlObject']
        self.ControlObjectLimitValue = Controlconfig['ControlObjectLimitValue']        
        self.ControlTopic = Controlconfig['ControlTopic']
        self.ControlRespFrom = Controlconfig['ControlRespFrom']
        self.ControlCounts = Controlconfig['ControlCounts']
        self.PFC_INTERVAL_TIME = Controlconfig['PFC_INTERVAL_TIME']
        self.PFC_ACTION_TIME = Controlconfig['PFC_ACTION_TIME']
        self.ControlParameter = {'PFC_WORK_MODE': None, 'PFC_INTERVAL_TIME': None, 'PFC_ACTION_TIME': None, 'MultiGroupID': 0}         
        self.ControlCount = 0
        self.ControlStatus = None
        self.ControlMqttPubMsg = MqttPublish(MqttPublishconfig)
        self.ControlDataform = None
        self.ControlStrategy = int(Controlconfig['ControlStrategy'])
        self.parameterdf = None
        self.logger = Logger.logger.logger          

    def setTimeStamp(self):
        self.ControlCMD.time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def setMqttData(self, ControlTag=None, ControlValue=None):
        if ControlTag is None or ControlValue is None:
            print()
            self.ControlCMD.data = None
        else:
            self.ControlCMD.data = [{"path": ControlTag, "value": ControlValue}]           

    def setMqttFrom(self, strValue:str):
        self.ControlCMD.From = strValue

    def getCommandString(self):
        if self.ControlCMD is not None:
            return self.ControlCMD.json().replace("From", "from")
        else:
            print("control command is None".upper())
            return None

    def ControlMsgOutput(self, ControlTag, ControlValue):
        print("\n")
        print("===============================================================================================")
        print(("Control message : Control Tag = %s, Control Value = %s" %(ControlTag, ControlValue)).upper())
        print("===============================================================================================")
        print("\n")

    #def ControlCommandProcessing(ControlTag, ControlValue, df=None):
    #    if df is not None and (df[ControlTag][0] == ControlValue):
    #        return
    #    ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, ControlForm) 
    #    ControlMsgOutput(ControlTag, ControlValue)

    def ControlCommandSend(self, ControlTag=None, ControlValue=None, mqdf=None):
        ret = -1
        if ControlTag is None or ControlValue is None or df is None:
            print("It does not send command, have someting woring!".upper())
            ret = -1
        else:            
            ControlProcessAndMqttPublish(ControlTag, ControlValue, Controltopic, self.ControlResForm) 
            ControlMsgOutput(ControlTag, ControlValue)
            ret = 1
        return ret        

    def ControlStrategy_Normal(self, mqttdf, ControlParameter):
        if float(mqttdf[self.ControlObject][0]) >= self.ControlObjectLimitValue:
            ControlParameter['PFC_WORK_MODE'] = str(1)
            try:
                ControlParameter['PFC_INTERVAL_TIME'] = float(mqttdf["PFC_INTERVAL_TIME"].values[0])
                ControlParameter['PFC_ACTION_TIME'] = float(mqttdf["PFC_ACTION_TIME"].values[0])
            except:
                ControlParameter['PFC_INTERVAL_TIME'] = str(self.PFC_INTERVAL_TIME)
                ControlParameter['PFC_ACTION_TIME'] = str(self.PFC_ACTION_TIME)                            
            ### PFC_WORK_MODE
            #ControlCommandSend(ControlTag="PFC_WORK_MODE", ControlValue=str(1), df=mqttdf)
            ### PFC_INTERVAL_TIME   
            #ControlCommandSend(ControlTag="PFC_INTERVAL_TIME" , ControlValue=str(self.PFC_INTERVAL_TIME), df=mqttdf)
            ### PFC_ACTION_TIME
            #ControlCommandSend(Control
            pass
        else:
            ControlParameter['PFC_WORK_MODE'] = str(0)
            ControlParameter['PFC_INTERVAL_TIME'] = str(self.PFC_INTERVAL_TIME)
            ControlParameter['PFC_ACTION_TIME'] = str(self.PFC_ACTION_TIME)  
            pass  
        ControlParameter['MultiGroupID'] = 0
        return ControlParameter

    def ControlStrategy_MultiGroup(self, mqttdf, ControlParameter):
        if float(mqttdf[self.ControlObject][0]) >= self.ControlObjectLimitValue:
            ControlObjectValue = float(mqttdf["PFC_CURRENT_IN1"].values[0])
            index = np.logical_and(self.parameterdf["Concentration_Min"].values <= ControlObjectValue, 
                           ControlObjectValue <= self.parameterdf["Concentration_Max"].values)        
            if sum(index) >= 1:
                ControlParameter['PFC_WORK_MODE'] = str(1)
                ControlParameter['PFC_INTERVAL_TIME'] = str(self.parameterdf["Interval_time"].values[index][0])
                ControlParameter['PFC_ACTION_TIME'] = str(self.parameterdf["Action_time"].values[index][0])   
                ControlParameter['MultiGroupID'] = int(np.array([1, 2, 3, 4])[index][0])
                pass
            else:
                print("\n")
                print("multigroup control's range error!".upper())
                print("Control Object Value = %f".upper()%(ControlObjectValue))
                print("parameterdf = \n")
                print(self.parameterdf)
                print("control strategy using config's parameter!".upper())
                ControlParameter['PFC_WORK_MODE'] = str(1)
                ControlParameter['PFC_INTERVAL_TIME'] = str(self.PFC_INTERVAL_TIME)
                ControlParameter['PFC_ACTION_TIME'] = str(self.PFC_ACTION_TIME)    
                ControlParameter['MultiGroupID'] = 0
                pass
            pass
        else:
            ControlParameter['PFC_WORK_MODE'] = str(0)
            ControlParameter['PFC_INTERVAL_TIME'] = str(self.PFC_INTERVAL_TIME)
            ControlParameter['PFC_ACTION_TIME'] = str(self.PFC_ACTION_TIME)  
            pass     
        return ControlParameter

    def ControlProcess(self, mqttdf):
        ControlParameter = self.ControlParameter.copy() 
        if self.ControlCount >= self.ControlCounts - 1: 
            if self.ControlStrategy == 2:
                ControlParameter = self.ControlStrategy_MultiGroup(mqttdf, ControlParameter)                
            else:
                ControlParameter = self.ControlStrategy_Normal(mqttdf, ControlParameter)            
            self.ControlStatus = 1    
            self.ControlCount = 0  
            pass
        else:
            self.ControlStatus = 0
            self.ControlCount += 1 
            pass
        return ControlParameter

        #if float(mqttdf[self.ControlObject][0]) >= self.ControlObjectLimitValue:
        #    if self.ControlCount >= self.ControlCounts - 1: 
        #        ControlParameter['PFC_WORK_MODE'] = str(1)
        #        ControlParameter['PFC_INTERVAL_TIME'] = str(self.PFC_INTERVAL_TIME)
        #        ControlParameter['PFC_ACTION_TIME'] = str(self.PFC_ACTION_TIME)
        #        self.ControlStatus = 1
        #        self.ControlCount = 0  
        #        ### PFC_WORK_MODE
        #        #ControlCommandSend(ControlTag="PFC_WORK_MODE", ControlValue=str(1), df=mqttdf)
        #        ### PFC_INTERVAL_TIME   
        #        #ControlCommandSend(ControlTag="PFC_INTERVAL_TIME" , ControlValue=str(self.PFC_INTERVAL_TIME), df=mqttdf)
        #        ### PFC_ACTION_TIME
        #        #ControlCommandSend(ControlTag="PFC_ACTION_TIME", ControlValue=str(self.PFC_ACTION_TIME), df=mqttdf)
        #        #self.ControlCount = 0   
        #        pass                               
        #    else:
        #        self.ControlStatus = 0
        #        self.ControlCount += 1 
        #        pass
        #    pass
        #else:    # control obejct value < object limit value
        #    if ControlCount >= self.ControlParameters['ControlCountLimit'] - 1:   
        #        ControlParameter['PFC_WORK_MODE'] = str(0)
        #        ControlParameter['PFC_INTERVAL_TIME'] = str(self.PFC_INTERVAL_TIME)
        #        ControlParameter['PFC_ACTION_TIME'] = str(self.PFC_ACTION_TIME)     
        #        self.ControlStatus = 1
        #        self.ControlCount = 0
        #        ### PFC_WORK_MODE                        
        #        #ControlCommandSend(ControlTag="PFC_WORK_MODE", ControlValue=str(0), df=mqttdf)
        #        #self.ControlCount = 0    
        #        pass  
        #    else:
        #        self.ControlCount += 1   
        #        pass
        #    pass
        #return ControlParameter

       


if __name__ == "__main__":   
    from Configure import Configure
    config = Configure(XmlFileName=r'config.xml')
    ## 創建mqtt物件與連線 
    Mqtt = MqttSource(config.MqttConnection)
    ## 創建mqtt publish
    ControlMqttPubMsg = MqttPublish(config.MqttPublish)
    ## 創建資料庫連線物件 
    SQLite = SQLiteSource(config.SQLite)
    ## 創建控制器物件 
    Controller = ControlSource(config.ControlParameters)    
    Controller.setTimeStamp()
    
    ## setting control parameter
    ControlTag = "PFC_CURRENT_IN1_4MA"
    ControlValue = "4.23"
    Control.setControlData(ControlTag, ControlValue)
    #print(Control.ControlCMD.json())
    Control.setControlForm("abcdef")
    print(Control.getCommandString())

    Mqtt.mqtt_pub(topic=Controltopic, msg=ControlMqttPubMsg.getMqttInfoString().replace("From", "from"))
