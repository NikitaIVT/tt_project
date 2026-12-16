class DuplicateValueError(Exception):
    def __init__(self, field: str, value: str):
        self.field = field
        self.value = value