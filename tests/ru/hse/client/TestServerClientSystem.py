import os
import time
import socket
import pytest
from subprocess import Popen, PIPE, STDOUT, TimeoutExpired
from pathlib import Path
from random import randint

from ru.hse.client.Client import Client


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_server(process, log_path: Path, port: int, timeout_s: float = 30.0):
    # The JAR prints this message only after registering all HTTP routes.
    marker = f"Server is running on http://localhost:{port}".encode("ascii")
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(
                f"Java server exited with code {process.returncode}.\n"
                + log_path.read_text(encoding="utf-8", errors="replace")
            )
        if marker in log_path.read_bytes():
            return
        time.sleep(0.1)
    raise RuntimeError(
        f"Server did not become ready on port {port}.\n"
        + log_path.read_text(encoding="utf-8", errors="replace")
    )


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        project_root = Path(__file__).resolve().parents[4]
        jar_path = project_root / "server" / "HomeTask04Java.jar"
        server_dir = tmp_path_factory.mktemp("bank-server")
        log_path = server_dir / "server.log"
        port = _free_port()

        with log_path.open("wb") as log:
            process = Popen(
                ["java", "-jar", str(jar_path), str(port)],
                cwd=str(server_dir),
                stdin=PIPE,
                stdout=log,
                stderr=STDOUT,
                text=True,
            )

        try:
            _wait_server(process, log_path, port)
            yield f"http://127.0.0.1:{port}"
        finally:
            if process.poll() is None:
                try:
                    if process.stdin:
                        process.stdin.write("stop\n")
                        process.stdin.flush()
                    process.wait(timeout=5)
                except (OSError, TimeoutExpired):
                    process.terminate()
                if process.poll() is None:
                    try:
                        process.wait(timeout=3)
                    except TimeoutExpired:
                        process.kill()
                        process.wait()
            if process.stdin:
                process.stdin.close()

    @pytest.fixture(autouse=True)
    def setup_client(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        #arrange
        rand_value = randint(0, 2000)
        login = f"loginRegisterCorrect_{rand_value}"

        #act
        account = self.client.register(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        #arrange
        rand_value = randint(0, 2000)
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        #act
        account = self.client.login(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
