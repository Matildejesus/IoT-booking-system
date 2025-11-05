from common.network.serverPickle import ServerPickle
from common.database.waitlist import Waitlist
from common.database.waitlist_dao import WaitlistDAO
from common.exceptions import DatabaseError
from datetime import datetime


class WaitlistServices:
    
    @staticmethod
    def make_waitlist(payload) -> ServerPickle:
        try:
            user_id = payload.get("user_id")
            time_start = payload.get("time_start")
            time_finish = payload.get("time_finish")
            created_at = datetime.now()
            
            new_waitlist = Waitlist(
                user_id=user_id,
                time_start=time_start,
                time_finish=time_finish,
                created_at=created_at
            )

            print(f"NEW WAITLIST: {new_waitlist}")
            result = WaitlistDAO.insert_waitlist(new_waitlist)
            print(result)
            return ServerPickle("Success", "Waitlist added to database")
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to make a waitlist.")
        
    @staticmethod
    def return_waitlists(payload) -> ServerPickle:
        try:
            user_id = payload.get("user_id")
            waitlists = WaitlistDAO.get_waitlists_for_user(user_id)
            print(f"WAITLISTS: {waitlists}")
            return ServerPickle("Success", waitlists)

        except DatabaseError:
            return ServerPickle("Error", "Currently unable to fetch the waitlist.")