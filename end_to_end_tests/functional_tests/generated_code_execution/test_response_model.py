import asyncio
from http import HTTPStatus
from typing import get_type_hints

import httpx2
import pytest

from end_to_end_tests.generated_client import generate_client_from_inline_spec


@pytest.mark.parametrize(
    "config",
    ["", "class_overrides: {Response: {class_name: Response, module_name: payload}}"],
    ids=["default-module", "overridden-module"],
)
def test_response_model_and_detailed_wrapper(config: str) -> None:
    with generate_client_from_inline_spec(
        """
paths:
  /item:
    get:
      operationId: get_item
      parameters:
        - in: query
          name: search
          schema: {type: string}
      responses:
        "200":
          description: The item
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/Response"
components:
  schemas:
    Response:
      type: object
      required: [value]
      properties:
        value: {type: string}
""",
        config=config,
    ) as generated:
        endpoint = generated.import_module(".api.default.get_item")
        model = generated.import_symbol(".models", "Response")
        wrapper = generated.import_symbol(".types", "Response")
        client_class = generated.import_symbol(".client", "Client")

        def respond(request: httpx2.Request) -> httpx2.Response:
            assert request.url.path == "/item"
            assert not request.url.query
            return httpx2.Response(200, json={"value": "example"})

        transport = httpx2.MockTransport(respond)
        expected = model(value="example")
        with client_class(base_url="http://test", httpx_args={"transport": transport}) as client:
            detailed = endpoint.sync_detailed(client=client)
            assert isinstance(detailed, wrapper)
            assert detailed.status_code == HTTPStatus.OK
            assert detailed.parsed == expected
            assert endpoint.sync(client=client) == expected

        async def verify_async() -> None:
            async with client_class(base_url="http://test", httpx_args={"transport": transport}) as client:
                detailed = await endpoint.asyncio_detailed(client=client)
                assert isinstance(detailed, wrapper)
                assert detailed.parsed == expected
                assert await endpoint.asyncio(client=client) == expected

        asyncio.run(verify_async())

        for detailed_fn in (endpoint.sync_detailed, endpoint.asyncio_detailed):
            assert get_type_hints(detailed_fn)["return"] == wrapper[model]
            assert "_types.Response[Response]" in detailed_fn.__doc__
        assert get_type_hints(endpoint._build_response)["return"] == wrapper[model]
        for simple_fn in (endpoint.sync, endpoint.asyncio):
            assert get_type_hints(simple_fn)["return"] == model | None
            assert simple_fn.__doc__.strip().endswith("Returns:\n    Response")
