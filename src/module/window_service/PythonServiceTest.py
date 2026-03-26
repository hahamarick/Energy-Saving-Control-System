import time
import random
from pathlib import Path
import sys
sys.path.append(r'C:\Users\User\Documents\workspace\python\fine-tek\precipitator\test\window_service')
from SMWinservice import SMWinservice

class PythonServiceTest(SMWinservice):
    _svc_name_ = "PythonServiceTest"
    _svc_display_name_ = "PythonServiceTest"
    _svc_description_ = "This's a  windows service."

    def start(self):
        self.isrunning = True

    def stop(self):
        self.isrunning = False

    def main(self):
        i = 0
        while self.isrunning:
            random.seed()
            x = random.randint(1, 1000000)
            Path(f'c:{x}.txt').touch()
            time.sleep(5)

if __name__ == '__main__':
    PythonServiceTest.parse_command_line()

