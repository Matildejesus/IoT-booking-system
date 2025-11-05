from typing import Optional, Any

class Bundle:
    """
    A simple class for putting objects or values of any type together into one payload if required.
    """
    
    def __init__(self, 
        obj_or_val_1 : Optional[Any] = None, 
        obj_or_val_2 : Optional[Any] = None, 
        obj_or_val_3 : Optional[Any] = None) -> None:

        self.obj_or_val_1 = obj_or_val_1
        self.obj_or_val_2 = obj_or_val_2
        self.obj_or_val_3 = obj_or_val_3