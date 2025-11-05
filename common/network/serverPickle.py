class ServerPickle:
    """
    Provides a uniform structure to send messages
    from a socket server to a socket client
    """
    def __init__(self, result, payload=None):
        self.result = result  # string "Success" or "Error"
        self.payload = payload  # any type
