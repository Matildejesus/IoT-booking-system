class ClientPickle:
    """
    Provides a uniform structure to send messages
    from a socket client to a socket server
    """
    def __init__(self, function, payload=None):
        self.function = function  # string
        self.payload = payload  # any type
