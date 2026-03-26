from utility.Logger import Logger
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import paho.mqtt.client as mqtt

class MqttSource(object):
    def initial(self, Host, Port, Username, Password, MsgTopic, Timeout):
        self.logger = Logger.logger.logger    
        self.Host = Host
        self.Port = Port
        self.Username = Username
        self.Password = Password
        self.msgTopic = MsgTopic
        self.Timeout = Timeout        
        self.mqtt_client = mqtt.Client()        
        self.mqtt_connect_ret = -1

    def __init__(self, MqttConnection):
        return self.initial(MqttConnection['Host'], MqttConnection['Port'], MqttConnection['Username'], 
            MqttConnection['Password'], MqttConnection['MsgTopic'], MqttConnection['Timeout'])
    
    def mqtt_connection(self, auth=False):
        if auth:
            self.mqtt_client.username_pw_set(self.Username, self.Password)
        try:
            self.mqtt_connect_ret = self.mqtt_client.connect(host=self.Host, port=int(self.Port), keepalive=int(self.Timeout))
        except:
            self.mqtt_connect_ret = -1
            self.logger.warning("mqtt broker connection failure!".upper())

    def mqtt_disconnection(self):
        self.mqtt_connect_ret = -1
        self.mqtt_client.disconnect()
        
    def mqtt_pub(self, topic=None, msg=None, qos=0):
        if self.mqtt_connect_ret != 0:
            self.logger.warning("mqtt connection failure!".upper())
        if topic is None or len(topic) < 1:
            self.logger.warning("mqtt topic is something wrong!".upper())        
        ret = self.mqtt_client.publish(topic, msg, qos=0)
        if ret.rc != 0:
            self.logger.warning("mqtt publish failure!".upper())        
            self.mqtt_connect_ret = ret.rc
    
    def mqtt_sub(self, client, topic, Q=None):
        def on_connect(client, userdata, flags, rc):            
            #print("SUBSCRIBE MQTT_MESSAGE_SUCCESS = ".upper() + str(rc))
            client.subscribe(topic)

        def on_message(client, userdata, msg):                
            ## 轉換編碼utf-8才看得懂中文        
            if Q is not None:
                Q.q.put(msg.payload.decode('utf-8'))
            else:
                self.logger.warning("queue is no data".upper())

        ## 開始連線，執行設定的動作和處理重新連線問題    
        client.on_connect = on_connect    # 設定連線的動作
        client.on_message = on_message    # 設定接收訊息的動作    
        client.loop_forever()
        pass    

class MqttData(BaseModel):
    name: str
    id: str = "*"
    command: str = "report"    
    From: str = None
    data_num: str = "1"
    time: str = None 
    data:dict = None

class MqttPublish(object):
    def initial(self, name, id, command, data_num):        
        self.MqttInfo = MqttData(name=name, id=id, command=command, data_num=data_num)

    def __init__(self, MqttPubconfig):
        return self.initial(MqttPubconfig['GatewayName'], MqttPubconfig['id'], 
                            MqttPubconfig['command'], MqttPubconfig['data_num'])

    def setMqttInfoname(self, strValue:str):
        self.MqttInfo.name = strValue

    def setMqttInfoid(self, strValue:str):
        self.MqttInfo.id = strValue

    def setMqttInfocommand(self, strValue:str):
        self.MqttInfo.command = strValue

    def setMqttInfoFrom(self, strValue:str):
        self.MqttInfo.From = strValue

    def setMqttInfodata_num(self, strValue:str):
        self.MqttInfo.data_num = strValue

    def setMqttInfotime(self, strValue:str):
        self.MqttInfo.time = strValue

    def setMqttInfonowtime(self):
        self.MqttInfo.time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def setMqttInfoData(self, data):
        if isinstance(data, list):
            self.MqttInfo.data = data            
        else:
            if not isinstance(data, dict):
                 self.logger.error("mqtt publish data is not dict!")
                 self.MqttInfo.data = None
            else:
                self.MqttInfo.data = [data]                      

    def getMqttInfoString(self):
        if self.MqttInfo is not None:
            return self.MqttInfo.json().replace("From", "from")

if __name__ == "__main__":
    from Configure import Configure
    import threading
    import queue
    import time

    config = Configure(XmlFileName=r'config.xml')
    Mqtt = MqttSource(config.MqttConnection)

##==============================================================================================
    Q = queue.Queue(50)     
    isSubThreading = False
    while True:       
        if Mqtt.mqtt_connect_ret != 0:               
            ## mqtt connection
            Mqtt.mqtt_disconnection()
            Mqtt.mqtt_connection(auth=True)

            ## create threading of subscribe
            if not isSubThreading:
                isSubThreading = True
                topic =  config.MqttConnection["MsgTopic"]
                ob1 = threading.Thread(target=Mqtt.mqtt_sub, args=(Mqtt.mqtt_client, topic), kwargs=dict(Q=Q))
                ob1.start()  
                pass

            if Mqtt.mqtt_connect_ret != 0:
                self.logger.warning("retry connect to mqtt broker after 5 second!".upper())
                time.sleep(5)
            else:
                print("mqtt connect success!".upper())
                pass
            Q.queue.clear()
            continue        
        
        ## mqtt publish
        PublishFlag = False
        if PublishFlag:
            topic = "testing_sub"
            msg = datetime.now().strftime("%Y-%m-%d %H:%M:%S")        
            Mqtt.mqtt_pub(topic=topic, msg=msg)            
            print("publish".upper(), msg)

        ## get mqtt subscribe data
        if Q.empty():
            print("現在還未生產!")
            time.sleep(1)
        else:
            # 取得mqtt q的資料
            print("subcribe = ".upper(),Q.get())
            pass
        time.sleep(1)

##==============================================================================================
    ### mqtt connection
    #Mqtt.mqtt_connection(auth=True)
    #if Mqtt.mqtt_connect_ret == 0:
    #    print("mqtt connected success!".upper())

    ### mqtt publish
    #if False:       
    #    topic = "testing"
    #    data = {'PFC_Removal_Efficiency': 90, "PFC_Power_Efficiency": 80}
    #    MqttPubMsg = MqttPublish(config.MqttPublish)
    #    MqttPubMsg.setMqttInfoTimestamp()
    #    MqttPubMsg.setMqttInfoData(data)
    #    Mqtt.mqtt_pub(topic=topic, msg=MqttPubMsg.getMqttInfoString())    

    ### mqtt subscribe    
    #if False:        
    #    Q = queue.Queue(50)      
    #    topic = config.MqttConnection['MsgTopic']
    #    Mqtt.mqtt_sub(Mqtt.mqtt_client, topic, Q)

    ### mqtt subscribe + queeu
    #if True:
    #    Q = queue.Queue(50)      
    #    if Mqtt.mqtt_connect_ret == 0:
    #        topic = config.MqttConnection['MsgTopic']
    #        topic = "testing_sub"
    #        ob1 = threading.Thread(target=Mqtt.mqtt_sub, args=(Mqtt.mqtt_client, topic), kwargs=dict(Q=Q))
    #        ob1.start()   

    #    ## main
    #    while True:
    #        if Q.empty():
    #            print("現在還未生產!")
    #            time.sleep(1)
    #        else:
    #            # 取得mqtt q的資料
    #            print(Q.get())

    ## mqtt 連線斷開
    #Mqtt.mqtt_disconnection()

