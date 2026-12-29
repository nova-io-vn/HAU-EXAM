"""Production API client that renews an expired access session during long runs."""
from prod import Client as BaseClient

class Client(BaseClient):
    def __init__(self, code):
        self.code=code
        super().__init__(code)

    def api(self,path,body=None):
        try:
            return super().api(path,body)
        except RuntimeError as error:
            if not error.args or error.args[0][0]!=401 or path=='auth/web/login':
                raise
            super().__init__(self.code)
            return super().api(path,body)
