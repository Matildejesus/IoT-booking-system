# Reference:https://chatgpt.com/s/t_68d3572757c48191b039c36ebeca6937
from pprint import pformat

class ReprMixin:
    """
    A helper class to be inherited by database model classes.
    Enables object representation as string.
    """
    def __repr__(self):
        
        clean_attrs = {}
        for k, v in self.__dict__.items():
            # Clean up private name:
            if k.startswith(f"_{self.__class__.__name__}__"):
                # Strip class name:
                k = k.split("__", 1)[1]
            clean_attrs[k] = v

        # Use pprint’s pformat for nice formatting:
        attrs_str = pformat(clean_attrs, indent=4, width=80, compact=False)
        return f"{self.__class__.__name__}({attrs_str})"
