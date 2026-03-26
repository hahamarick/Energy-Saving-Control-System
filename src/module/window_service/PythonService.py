import os 
import logging
import inspect
import time

import sys
sys.path.append(r'C:\Users\User\Documents\workspace\python\fine-tek\precipitator\test\window_service')
from SMWinservice import SMWinservice

class PythonServiceTest(SMWinservice):
    '''Base class to create winservice in Python'''
    _svc_name_ = "PythonService"
    _svc_display_name_ = "PythonService"
    _svc_description_ = "That's a Python PythonService Test!" 

    def get_logger():
        logger = logging.getLogger('[PythonService]')
        this_file = inspect.getfile(inspect.currentframe())
        dirpath = os.path.abspath(os.path.dirname(this_file))
        handler = logging.FileHandler(os.path.join(dirpath, "service_log.txt"))

        formatter = logging.Formatter('%s(asctime)s %(name)-12s %(levelname)-8s %(message)s')
        handler.setFormatter(formatter)
    
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        return logger     

    logger = get_logger()

    def start(self):       
        self.logger.info("service is running...") 
        self.isrunning = True

    def stop(self):
        self.logger.info("service is stop....")
        self.isrunning = False

    def main(self):
        i = 0
        while self.isrunning:
            self.logger.info("I am running...")
            time.sleep(2)
            

if __name__ == '__main__':
    PythonServiceTest.parse_command_line()

