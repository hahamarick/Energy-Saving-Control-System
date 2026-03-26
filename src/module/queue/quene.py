#!/usr/bin/env python 
# -*- coding:utf-8 -*- 
import  time 
import  queue 
import  threading

q = queue.Queue(10)      #生成一個隊列，用來保存“包子”，最大數量為10

def  productor(i): 
    #廚師不停地每2秒做一個包子
    while  True : 
        q.put("廚師%s做的包子！" % i) 
        time.sleep (2)

def  consumer(j): 
    #顧客不停地每秒吃一個包子
    while  True : 
        print("顧客%s吃了一個%s " % (j, q.get())) 
        time.sleep(1)


#實例化了3個生產者（廚師）
for i in range (3): 
    t = threading.Thread(target = productor, args = (i , )) 
    t.start() 
#實例化了10個消費者（顧客）
for j in range(10): 
    v = threading.Thread(target = consumer, args = (j , )) 
    v.start()