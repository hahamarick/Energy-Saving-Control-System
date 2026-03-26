import signal
import time
# Define signal handler function
def myHandler(signum, frame):
    print("Now, it's the time")
    exit()

# register signal.SIGALRM's handler 
signal.signal(signal.SIGALRM, myHandler)
signal.alarm(5)

cn = 0
while True:
    print(cn)
    print('not yet')
    cn+1
    time.sleep(0.1)