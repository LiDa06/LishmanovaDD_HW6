from unittest.mock import create_autospec

from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager


def test_register_and_logout_with_zero_session():
    auth = create_autospec(IAuthorizationSource)
    data = create_autospec(IAccountDataSource)
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    manager = AccountManager(auth, data)

    account = manager.register("first-user", "password")

    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account) is True
    auth.logout.assert_called_once_with("first-user", 0)
