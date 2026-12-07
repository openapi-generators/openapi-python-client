import inspect

import pytest

from end_to_end_tests.functional_tests.helpers import with_generated_client_fixture, with_generated_code_imports


@with_generated_client_fixture(
    """
components:
  securitySchemes:
    ApiKeyAuth:
      type: apiKey
      in: header
      name: X-API-Key
paths:
  /no-security:
    get:
      operationId: noSecurity
      responses:
        "200": {description: OK}
  /empty-security:
    get:
      operationId: emptySecurity
      security: []
      responses:
        "200": {description: OK}
  /required:
    get:
      operationId: required
      security:
        - ApiKeyAuth: []
      responses:
        "200": {description: OK}
  /anonymous:
    get:
      operationId: anonymous
      security:
        - {}
      responses:
        "200": {description: OK}
  /optional:
    get:
      operationId: optional
      security:
        - ApiKeyAuth: []
        - {}
      responses:
        "200": {description: OK}
"""
)
@with_generated_code_imports(".client.AuthenticatedClient", ".client.Client")
class TestEndpointSecurity:
    @pytest.mark.parametrize(
        "module_name,requires_auth",
        [
            ("no_security", False),
            ("empty_security", False),
            ("required", True),
            ("anonymous", False),
            ("optional", False),
        ],
    )
    def test_client_type(self, generated_client, AuthenticatedClient, Client, module_name, requires_auth):
        module = generated_client.import_module(f".api.default.{module_name}")
        annotation = inspect.signature(module.sync_detailed).parameters["client"].annotation
        assert annotation == (AuthenticatedClient if requires_auth else AuthenticatedClient | Client)
