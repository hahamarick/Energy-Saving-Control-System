#!/usr/bin/env python 
# -*- coding:utf-8 -*- 
import time 
import queue 
import threading
import random
import paho.mqtt.client as mqtt


## 生成一個隊列，用來保存訂閱資訊”
q = queue.Queue(50)      

## mqtt連線設定
# 初始化地端程式
topic = "sensors/temperature"
client = mqtt.Client()
mqtt_conn_ret = client.connect("192.168.128.155", 1883, 60)    


def mqtt_sub():
    def on_connect(client, userdata, flags, rc):
        print("Connected with result code " + str(rc))
        # 將訂閱主題寫在on_connet中
        # 如果我們失去連線或重新連線時 
        # 地端程式將會重新訂閱
        client.subscribe(topic)


    def on_message(client, userdata, msg):    
        # 轉換編碼utf-8才看得懂中文
        #print(msg.topic + " " + msg.payload.decode('utf-8'))
        q.put(msg.topic + " " + msg.payload.decode('utf-8'))

    ## 開始連線，執行設定的動作和處理重新連線問題
    # 設定連線的動作
    client.on_connect = on_connect
    # 設定接收訊息的動作
    client.on_message = on_message    
    # 設定連線資訊(IP, Port, 連線時間)
    # 也可以手動使用其他loop函式來進行連接
    client.loop_forever()


if "__init__" == "__main__":
    if mqtt_conn_ret == 0:
        job1 = threading.Thread(target = mqtt_sub)
        job1.start()    

        ## 主程式開始
        while True:
            if q.empty():
                print("現在還未生產!")
                time.sleep(1)
            else:
                # 取得mqtt q的資料
                print(q.get())
                # mqtt publish
                msg = {"my father":"Jesus"}
                res = client.publish("test", json.dumps(msg), qos=0)
                print(res)

                ## 資料儲存過程
                pass

                ## 指標計算過程
                pass

                ## 節控控制策略過程
                pass

            # 程序休息時間
            time.sleep (1)

    # mqtt 連線斷開
    client.disconnect()

