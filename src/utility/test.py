import json
import pandas as pd





#msgdf = pd.DataFrame()

#msgdf

#mqtt_msg = '{"name":"FT-GW00","id":"*","command":"report","from":"/FT-GW00/Modbus/Event","data_num":"58","time":"2021-07-23 17:57:36","data":[{"path":"PFC_CURRENT_IN1","datatype":"FLOAT32","value":"4","quality":"192"},{"path":"PFC_CURRENT_IN2","datatype":"FLOAT32","value":"4.661","quality":"192"}]}'
#mqtt_df = mqttMsgConvertDataFrame(jsonStrConvertjsonDict(mqtt_msg))
#mqtt_df.rename(columns={'path': 'tag'}, inplace=True)

#msg =  { 
#    'name' : 'ACME', 
#    'shares' : 100, 
#    'price' : 542.23 
#} 

#json_str = json.dumps(msg)

#json_str

#json.loads(json_str)


class A():
    a = 10
    b = 20

class B(object):
    def __init__(sef):
        c1 = 1
        c2 = 2
        a = A()
        print(A.a)
    
    
class B(A, C):    
    def __init__(self):
        cc = C()
        print('init')
        print(C.c1)

    print(A.a)
    print(A.b)

CC = B()
