from datetime import datetime
from builtins import isinstance
import numpy as np
import pandas as pd
import json

class Util(object):
    @staticmethod
    def composeRwoKeyv1(tag, currentTimeString):
        if not isinstance(tag,str):
            print(tag)
        return tag + "-" + currentTimeString
     
    @staticmethod
    def getCurrentTimeForHbasePostfix():
        return convertHbaseTimePostfix(datetime.now())
     
    @staticmethod
    def makeRowKeyValuePair(tagValuePairs, userSpecifyTime = None):
        rowKeyValuePairs = list()
        if userSpecifyTime == None:
            currentTimeString = Util.getCurrentTimeForHbasePostfix()
        else:
            currentTimeString = userSpecifyTime
        for tagValuePair in tagValuePairs:
            rowKeyValuePairs.append((Util.composeRwoKeyv1(tagValuePair[0],\
            currentTimeString),tagValuePair[1]))
        return (rowKeyValuePairs, currentTimeString)
    
    @staticmethod
    def convert1DNumpyIfNotDoubleToStr(data, seperateChar = ','):
        if data is None:
            return ""
        elif isinstance(data, np.ndarray):
            return seperateChar.join([str(v) for v in data.reshape(-1)])
        elif data == np.nan:
            return np.nan
        else:
            return str(data)
    
    @staticmethod
    def convert1DNumpyToStr(data, seperateChar = ','):
        if data is None:
            return ""
        else:
            return seperateChar.join([str(v) for v in data])

    @staticmethod
    def convertListToStr(listData, seperateChar = ','):
        if listData is None:
            return ""
        else:
            return seperateChar.join(str(data) for data in listData)

def jsonStrConvertjsonDict(json_str:str=None):
    if len(json_str) <= 0 or json_str is None:
        return None
    return json.loads(json_str)

def mqttMsgConvertDataFrame(mqtt_msg:dict=None, topic='data', TimeStampIndex=None)->pd.DataFrame:    
    if len(mqtt_msg) <= 0 or mqtt_msg is None:  
        print("mqtt_message have no deata!".upper())
        return None
    mqttdf = pd.json_normalize(mqtt_msg[topic])
    if TimeStampIndex is None:
        mqttdf['TimeStamp'] = [mqtt_msg['time']]*len(mqttdf)
        pass
    else:
        mqttdf.set_index([[mqtt_msg['time']]*len(mqttdf)], inplace=True)
    return mqttdf

def DataFrameConvert(df, DelColumns=['tag', 'value']):
    df = df[df.quality.values.astype(int) == 192]
    if df.empty:
        return None
    else:
        newdf = pd.DataFrame([df.value.values], columns=df.tag.values)
        newdf['TimeStamp'] = df.TimeStamp[0]
        return newdf        

if __name__ == "__main__":    
    msg = '{"name":"FT-GW00","id":"*","command":"report","from":"/FT-GW00/Modbus/Event",\
           "data_num":"58","time":"2021-07-2317:57:36",\
           "data":[{"path":"PFC_CURRENT_IN1","datatype":"FLOAT32","value":"4","quality":"192"},\
                   {"path":"PFC_CURRENT_IN2","datatype":"FLOAT32","value":"4.661","quality":"192"}]}'    

    mqttdf = mqttMsgConvertDataFrame(mqtt_msg=jsonStrConvertjsonDict(msg), topic="data")