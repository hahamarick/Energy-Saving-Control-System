import queue 
from utility.Logger import Logger

class QueueSource(object):
    def initial(self, QueueNumber=10):        
        if QueueNumber < 10:
            queueNumbers = 10
        self.logger = Logger.logger.logger  
        self.q = queue.Queue(QueueNumber)
        pass

    def __init__(self, Queue):
        return self.initial(int(Queue['QueueNumber']))
    pass

if __name__ == "__main__":
    from Configure import Configure

    config = Configure(XmlFileName=r'config.xml')
    Q = QueueSource(config.Queue)
    Q.q.put("123")
    print(Q.q.get())