import xml.etree.ElementTree as ET
import datetime

class Configure(object):
    @staticmethod
    def getRootContent(RootName, XmlFileName=r'../config.xml'):
        tree = ET.parse(XmlFileName)
        root = tree.getroot()
        result = root.find(RootName)
        return result

    def __init__(self, XmlFileName=r'../config.xml'):
        ## xmlFileName
        self.XmlFileName = XmlFileName

        ## SQLite
        RootContent = self.getRootContent('SQLite', XmlFileName)
        self.SQLite = {
            'DBFilePath': RootContent.find('DBFilePath').text,
            'DBFileName': RootContent.find('DBFileName').text
        }

        ## MqttConnection
        RootContent = self.getRootContent('MqttConnection', XmlFileName)
        self.MqttConnection = {
            'Host': RootContent.find('Host').text,
            'Port': RootContent.find('Port').text,
            'Username': RootContent.find('Username').text,
            'Password': RootContent.find('Password').text,
            'MsgTopic': RootContent.find('MsgTopic').text,
            'Timeout': RootContent.find('Timeout').text            
            }

        ## Mqtt publish parameter
        RootContent = self.getRootContent('MqttPublish', XmlFileName)
        self.MqttPublish = {
            'GatewayName': RootContent.find('GatewayName').text, 
            'id': RootContent.find('id').text, 
            'command': RootContent.find('command').text,
            'data_num': RootContent.find('data_num').text,
            }
        ## Control parameters
        RootContent = self.getRootContent('ControlParameters', XmlFileName)
        self.ControlParameters = {
             'ControlFlag': bool(int(RootContent.find('ControlFlag').text)),
             'ControlObject': RootContent.find('ControlObject').text,
             'ControlObjectLimitValue': float(RootContent.find('ControlObjectLimitValue').text), 
             'ControlTopic': RootContent.find('ControlTopic').text,
             'ControlRespFrom': RootContent.find('ControlRespFrom').text,
             'ControlCounts': int(RootContent.find('ControlCounts').text),
             'PFC_INTERVAL_TIME': str(RootContent.find('PFC_INTERVAL_TIME').text),
             'PFC_ACTION_TIME': str(RootContent.find('PFC_ACTION_TIME').text),
             'ControlStrategy': str(RootContent.find('ControlStrategy').text)             
            }

        ## EventLog
        RootContent = self.getRootContent('EventLog', XmlFileName)
        self.EventLog = {
            'LogFilePath': RootContent.find('LogFilePath').text,
            'LogFileName': RootContent.find('LogFileName').text
            }

        ## Queue
        RootContent = self.getRootContent('Queue', XmlFileName)
        self.Queue = {
            'QueueNumber': RootContent.find('QueueNumber').text            
            }
        
        ## System             
        RootContent = self.getRootContent('System', XmlFileName)        
        self.RunFlag = int(RootContent.find('RunFlag').text)
        self.RuntOutput = int(RootContent.find('RuntOutput').text)
        self.SleepTime = float(RootContent.find('SleepTime').text)
        self.WriteCSV = int(RootContent.find('WriteCSV').text)        
        self.WriteToSQL = int(RootContent.find('WriteToSQLite').text)


if __name__ == "__main__":
    from Configure import Configure  
    config = Configure(XmlFileName=r'config.xml')
    print(config)