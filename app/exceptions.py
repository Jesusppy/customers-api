class CustomerNotFoundError(Exception):
    def __init__(self, customer_id: int) -> None:
        super().__init__(f"No existe el cliente con ID {customer_id}.")


class DuplicateEmailError(Exception):
    def __init__(self) -> None:
        super().__init__("Ya existe un cliente con ese correo electrónico.")
