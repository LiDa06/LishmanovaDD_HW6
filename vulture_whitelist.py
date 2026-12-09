# Vulture analyses src without the client application/tests. Keep public API.
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

Client  # Public entry point, instantiated by the supplied tests.
Client.get_account_manager  # Explicit diagnostic/testing access point.
OperationException.to_result_string  # Public representation of exceptions.
ApiClient.ping  # Contract of IAuthorizationSource, even if not called in src.
OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE
OperationResponse.ALREADY_INITIATED_RESPONSE
OperationResponse.NULL_ARGUMENT_EXCEPTION
