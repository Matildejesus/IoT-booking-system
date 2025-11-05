import secrets

class TokenGenerator:

    @staticmethod
    def generate_token() -> int:
        token = ""
        for i in range(8):
            token += str(secrets.randbelow(10))
        return int(token)
    
    # HOW BOOKING LOOKS LIKE
    # Booking({   'booking_id': 0,
    # 'for_maintenance': 'N',
    # 'room_number': '50.01.06',
    # 'time_booked': datetime.datetime(2025, 10, 1, 21, 30, 59, 200091),
    # 'time_finish': datetime.datetime(2025, 10, 31, 15, 45),
    # 'time_start': datetime.datetime(2025, 10, 31, 14, 45),
    # 'token': 4204598,
    # 'token_used': 'N',
    # 'user_id': 12222})