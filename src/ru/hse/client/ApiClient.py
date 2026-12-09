import shutil
import socket

# Ping uses an executable resolved by shutil.which, without a shell.
import subprocess  # nosec B404
import sys

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}/account/withdraw",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}/account/deposit",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def get_balance(self, login: str, session: int) -> OperationResponse:
        json_body = {"login": login, "session": session}
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}/account/balance",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def register(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}/register",
                json=data,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def ping(self, host: str, retry_count: int) -> bool:
        executable = shutil.which("ping")
        if executable is None:
            return False
        try:
            # Resolve the host to an IP address before passing it to the executable.
            address = socket.gethostbyname(host)
            count_flag = "-n" if sys.platform == "win32" else "-c"
            for _ in range(max(1, retry_count)):
                result = subprocess.run(  # nosec B603
                    [executable, count_flag, "1", address],
                    timeout=5,
                    check=False,
                )
                if result.returncode == 0:
                    return True
        except (OSError, subprocess.TimeoutExpired):
            return False
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}/login", json=data, headers=headers, timeout=10
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def logout(self, login: str, active_session: int) -> OperationResponse:
        json_body = {"login": login, "session": active_session}
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}/account/logout",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))
