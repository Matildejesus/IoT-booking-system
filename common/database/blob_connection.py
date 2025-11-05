import os
from dotenv import load_dotenv

class BlobConnection:

    @staticmethod
    def get_conn_str() -> str:
        """
        For accessing storage containers on Microsoft Azure Cloud Platform.
        Used to create and store text files and append log messages. 
        """
        load_dotenv()
        ACCOUNT_NAME = os.getenv("BLOB_ACCOUNT_NAME")
        ACCOUNT_KEY = os.getenv("BLOB_ACCOUNT_KEY")
        CONN_STR = (
            f"DefaultEndpointsProtocol=https;"
            f"AccountName={ACCOUNT_NAME};"
            f"AccountKey={ACCOUNT_KEY};"
            f"EndpointSuffix=core.windows.net"
        )
        return CONN_STR