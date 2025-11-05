import os


class Sensor:
    """Manages collecting data from the SenseHAT sensors"""

    def __init__(self, sense):
        self.sense = sense

    def get_all_params(self):
        """Collects data for all the parameters"""

        data = {
            "temperature": self.get_temp(),
            "humidity": self.get_humidity(),
            "pressure": self.get_pressure(),
        }
        return data

    def _get_cpu_temp(self):
        res = os.popen("vcgencmd measure_temp").readline()
        return float(res.replace("temp=", "").replace("'C\n", ""))

    def get_temp(self):
        """
        Gets avg of temp reading from the two sensors
        and compensates for CPU heating.
        This code is taken from Lecture 4.
        """
        try:
            t1 = self.sense.get_temperature_from_humidity()
            t2 = self.sense.get_temperature_from_pressure()
            t_cpu = self._get_cpu_temp()

            t = (t1 + t2) / 2
            t_corr = t - ((t_cpu - t) / 1.5)
            return t_corr
        except Exception:
            return None

    def get_humidity(self):
        try:
            return self.sense.get_humidity()
        except Exception:
            return None

    def get_pressure(self):
        try:
            return self.sense.get_pressure()
        except Exception:
            return None

