import paho.mqtt.client as mqtt  
import time  
import json  
import random

# *********************************************************************
# mqtt config
mqtt_server = "192.168.128.155"  
mqtt_port= 1883  
mqtt_alive = 60  
mqtt_topic = "sensors/temperature" 

# *********************************************************************
# mqtt broker connection
mqtt_client = mqtt.Client()  
mqtt_client.connect(mqtt_server, mqtt_port, mqtt_alive)    

# *********************************************************************
# mqtt publish
msg = {"my father":"Jesus"}
res = mqtt_client.publish(mqtt_topic, msg, qos=0)
print(res)

# *********************************************************************

payload = {'Temperature' : 123 , 'Time' : 2020}
json.dumps(payload)
res = mqtt_client.publish(mqtt_topic, json.dumps(payload), qos=0)
print(res)


while True:  
  t0 = random.randint(0,30)
  payload = {"dataChnId":dataChnId1,"value":t0}
  print(dataChnId1 + " : " + str(t0))
  mqtt_client.publish(MQTT_TOPIC1, json.dumps(payload), qos=1)
  time.sleep(10)