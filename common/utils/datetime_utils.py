from datetime import datetime, date, time
from zoneinfo import ZoneInfo

class DatetimeUtils:

    @staticmethod
    def now_melb() -> datetime:
        melb_tz = ZoneInfo("Australia/Melbourne")
        now_melb = datetime.now(melb_tz)
        return now_melb
    
    @staticmethod
    def today() -> date:
        now_melb = DatetimeUtils.now_melb()
        today = now_melb.date()
        return today
    
    @staticmethod
    def end_of_today() -> datetime:
        today = DatetimeUtils.today()
        end_of_today = datetime.combine(today, time(23, 59, 59))
        return end_of_today