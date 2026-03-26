import logging

class Logger(object):
    class __LoggerInst(object):
        def __init__(self):
            self.logger = logging.getLogger('Eventlog')
            self.msg_StreamHandler = logging.StreamHandler()
            self.msg_FileHandler = logging.FileHandler('Eventlog.log')
            self.msg_StreamHandler.setLevel(logging.WARNING )
            self.msg_FileHandler.setLevel(logging.WARNING)
            self.formater = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            self.msg_StreamHandler.setFormatter(self.formater)
            self.msg_FileHandler.setFormatter(self.formater)
            self.logger.addHandler(self.msg_StreamHandler)
            self.logger.addHandler(self.msg_FileHandler)

    logger = __LoggerInst()


if __name__ == '__main__':
    logger = Logger.logger.logger    
    logger.warning("logger inof testing!".upper())
    logger.error("logger error testing!".upper())
    pass