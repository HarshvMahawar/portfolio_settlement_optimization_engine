from uuid import uuid4


def get_unique_transfer_id():
    """
    Generated unique bank account tranfer id
    """
    return str(uuid4())
