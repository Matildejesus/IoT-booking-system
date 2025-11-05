from common.logging.remote_logger import log_call_remote
import time

try:
    from sense_hat import SenseHat
except Exception as e:
    print("sensehat import exception: ", e)

class SecurityServices:

    @staticmethod
    def handleRoomFaultAlert():
        """Causes the sensehat to flash red 10 times"""
        try:
            sense = SenseHat()
            red = (255,0,0)
            black = (0,0,0)
            for i in range(10):
                sense.clear(red)
                time.sleep(0.5)
                sense.clear(black)
                time.sleep(0.5)
        except Exception as e:
            print("sensehat flash exception: ", e)
