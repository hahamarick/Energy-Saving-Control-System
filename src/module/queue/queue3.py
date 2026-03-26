#!/usr/bin/env python 
# -*- coding:utf-8 -*- 
import  time 
import  queue 
import  threading
import random

q = queue.Queue(50)      #生成一個隊列，用來保存“包子”，最大數量為10

def  productor(): 
    #廚師不停地每2秒做一個包子
    cn = 1
    while True:            
        print("生產第%s個" % cn)
        q.put("生產第%s個" % cn) 
        time.sleep (random.randint(1, 5))
        if q.empty():
            cn = 1
        else:
            cn = cn + 1

def  consumer(): 
    #顧客不停地每秒吃一個包子
    while True: 
        print("取出-%s-資料" % (q.get())) 
        time.sleep(2)

if "__init__" == "__main__":
    job1 = threading.Thread(target = productor)
    job1.start()
    
    while True:
        if q.empty():
            print("現在還未生產!")
        else:
            print("取出-%s-資料" % (q.get())) 
        time.sleep (random.randint(1, 5))    

