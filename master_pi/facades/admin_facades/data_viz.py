import matplotlib
import threading
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib.ticker as ticker
import matplotlib.dates as mdates
from datetime import datetime
import pandas as pd

from common.logging.local_logger import log_call_local
from common.database.booking_dao import BookingDAO
from common.network.serverPickle import ServerPickle
from common.exceptions import DatabaseError

# Use a non-interactive backend:
matplotlib.use("Agg")
db_lock = threading.Lock()

class DataViz:

    @staticmethod
    def setup_fonts() -> None:
        font_path = "master_pi/static/fonts/Inter-VariableFont_opsz,wght.ttf"
        font = fm.FontProperties(fname=font_path)
        plt.rcParams["font.family"] = font.get_family()[0]

    @staticmethod
    @log_call_local("Usage")
    def error_fig() -> ServerPickle:
        DataViz.setup_fonts()
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "Database error",
                ha="center", va="center", fontsize=12, color="red")
        ax.axis("off")
        response = ServerPickle("Success", fig)
        plt.close(fig)

        return response
    
    @staticmethod
    @log_call_local("Usage")
    def bookings_for() -> ServerPickle:
        with db_lock:
            try:
                user_bookings = BookingDAO.get_bookings_for_maintenance(inverse=True)
            except DatabaseError:
                response = ServerPickle("Error", "Database error")
                return response
            
            today = pd.Timestamp.today()
            last_day = today + pd.Timedelta(days=14)

            # Today and next 14 days plus last 15 days:
            dates = pd.date_range(end=last_day.normalize(), periods=30)
            counts = pd.Series([0] * 30)

            for booking in user_bookings:
                for i in range(len(dates)):
                    if booking.get_time_start().date() == dates[i].date():
                        counts.iloc[i] += 1
            
            formatted_dates = dates.strftime("%d/%m/%Y")
            DataViz.setup_fonts()
            plt.figure(figsize=(8, 4), dpi=300)
            today_idx = 15  
            # Split into past and future:
            dates_past = formatted_dates[:today_idx+1]
            counts_past = counts[:today_idx+1]
            dates_future = formatted_dates[today_idx:]
            counts_future = counts[today_idx:]
            # Plot past (red):
            plt.plot(dates_past, counts_past, color="red", label = "Past")
            plt.fill_between(dates_past, counts_past, color="red", alpha=0.3)
            # Plot future (green):
            plt.plot(dates_future, counts_future, color="green", label = "Today and Future")
            plt.fill_between(dates_future, counts_future, color="green", alpha=0.3)
            plt.legend()
            plt.ylabel("Number of Bookings", labelpad=16)
            plt.gca().yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
            plt.suptitle(f"User Bookings Made For (Last 15 Days & Next 15 Days As Of {formatted_dates[15]})")
            plt.xticks(formatted_dates[::2], rotation=90)
            plt.gcf().set_facecolor("#eee")
            plt.tight_layout()

            # Get figure object:
            fig = plt.gcf()
            response = ServerPickle("Success", fig)
            plt.close(fig)

            return response
        
    @staticmethod
    @log_call_local("Usage")
    def bookings_times() -> ServerPickle:
        with db_lock:
            try:
                user_bookings = BookingDAO.get_bookings_for_maintenance(inverse=True)
            except DatabaseError:
                response = ServerPickle("Error", "Database error")
                return response
            
            today = pd.Timestamp.today()
            today_str = today.strftime("%d/%m/%Y")
            first_day = today - pd.Timedelta(days=14)
            last_day = today + pd.Timedelta(days=14)

            # Using arbitrary day to get times for date_range:
            start = datetime(2025, 1, 1, 8, 0)
            end = datetime(2025, 1, 1, 20, 0)

            # 8AM - 8PM (inclusive):
            time_rng = pd.date_range(start=start, end=end, freq="15min")
            counts = pd.Series([0] * len(time_rng))

            for booking in user_bookings:
                for i in range(len(time_rng)):
                    if time_rng[i].time() >= booking.get_time_start().time() and\
                    time_rng[i].time() <= booking.get_time_finish().time() and\
                    booking.get_time_start().date() >= first_day.date() and\
                    booking.get_time_finish().date() <= last_day.date():
                        counts.iloc[i] += 1

            DataViz.setup_fonts()
            plt.figure(figsize=(8, 4), dpi=300)
            plt.plot(time_rng, counts, color="purple")
            plt.fill_between(time_rng, counts, color="purple", alpha=0.3)
            plt.ylabel("Number of Bookings", labelpad=16)
            plt.gca().yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
            plt.suptitle(f"Popularity Of Booking Times (Last 15 Days & Next 15 Days As Of {today_str})")
            plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
            plt.xticks(time_rng[::2], rotation=90)
            plt.gcf().set_facecolor("#eee")
            plt.tight_layout()

            # Get figure object:
            fig = plt.gcf()
            response = ServerPickle("Success", fig)
            plt.close(fig)

            return response