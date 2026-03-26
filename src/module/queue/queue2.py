import time, threading, Queue
import requests

class Consumer (threading . Thread): 
    def __init__(self, queue):
        # 從python3 開始，繼承有了極大的改善
        super( ).__init__( )
        # 我喜歡用單下劃線去標識私有變量
        self ._queue = queue

    # 繼承了Thread類後，需要重寫run方法來自定義事件
    def run (self) : 
        while True :
            # msg即是我們說的消息，也是倉庫中的貨物
            msg = self._queue.get( )
            # 我會在生產者中加入quit關鍵字，保證程序能夠自動退出
            if isinstance ( msg , str ) and msg == 'quit' : 
                break 
            print( "I'm a thread, and I received {msg}!!")
        print ( 'Bye byes!' )


def producer ( ) :
   # 生產者生產一個新的隊列，用於存放消息
   queue = Queue . Queue ( )
   # 初始化一個消費者實例
   worker = Consumer ( queue )
   # 開啟消費者線程
   worker . start ( )   
   start_time = time . time ( )
   # 退出條件
   while time . time ( ) - start_time < 5 : 
       queue . put ( 'something at %s' % time . time ( ) ) 
       time . sleep ( 1 ) 
   queue . put ( 'quit' ) 
   worker . join ( )


if __name__ == '__main__' : 
   producer ( )

