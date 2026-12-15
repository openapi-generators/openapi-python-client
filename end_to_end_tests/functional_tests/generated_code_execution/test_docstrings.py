import ast
from inspect import cleandoc
from itertools import pairwise
from pathlib import Path
from typing import Any

from end_to_end_tests.functional_tests.helpers import (
    with_generated_client_fixture,
    with_generated_code_import,
)
from end_to_end_tests.generated_client import generate_client


class DocstringParser:
    lines: list[str]

    def __init__(self, item: Any):
        self.lines = [line.lstrip() for line in item.__doc__.split("\n")]

    def get_section(self, header_line: str) -> list[str]:
        lines = self.lines[self.lines.index(header_line) + 1 :]
        return lines[0 : lines.index("")]


@with_generated_client_fixture(
    """
components:
  schemas:
    MyModel:
      description: I like this type.
      type: object
      properties:
        reqStr:
          type: string
          description: This is necessary.
        optStr:
          type: string
          description: This isn't necessary.
        undescribedProp:
          type: string
      required: ["reqStr", "undescribedProp"]
"""
)
@with_generated_code_import(".models.MyModel")
class TestSchemaDocstrings:
    def test_model_description(self, MyModel):
        assert DocstringParser(MyModel).lines[0] == "I like this type."

    def test_model_properties(self, MyModel):
        assert set(DocstringParser(MyModel).get_section("Attributes:")) == {
            "req_str (str): This is necessary.",
            "opt_str (str | Unset): This isn't necessary.",
            "undescribed_prop (str):",
        }


def test_attribute_docstrings_preserve_examples():
    config_path = Path(__file__).parents[2] / "docstrings_on_attributes.config.yml"
    with generate_client(
        openapi_document="docstrings_on_attributes.yml",
        extra_args=[f"--config={config_path}", "--meta=none"],
        output_path="attribute-docstrings-with-examples",
    ) as generated_client:
        model_path = generated_client.output_path / "models" / "model_with_description.py"
        model = next(
            node for node in ast.parse(model_path.read_text(encoding="utf-8")).body if isinstance(node, ast.ClassDef)
        )

    docstrings = {
        declaration.target.id: cleandoc(docstring.value.value).strip()
        for declaration, docstring in pairwise(model.body)
        if isinstance(declaration, ast.AnnAssign)
        and isinstance(declaration.target, ast.Name)
        and isinstance(docstring, ast.Expr)
        and isinstance(docstring.value, ast.Constant)
        and isinstance(docstring.value.value, str)
    }
    assert ast.get_docstring(model) == "This is a nice model."
    assert docstrings["prop_with_no_desc"] == r"Example: C:\data\example"
    assert docstrings["prop_with_desc"] == 'A """quoted""" path C:\\pets.\n\nExample: C:\\pets\\"""sample"""'


@with_generated_client_fixture(
    """
tags:
    - name: service1
paths:
  "/simple":
    get:
      operationId: getSimpleThing
      description: Get a simple thing.
      responses:
        "200":
          description: Success!
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/GoodResponse"
      tags:
        - service1
    post:
      operationId: postSimpleThing
      description: Post a simple thing.
      requestBody:
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/Thing"
      responses:
        "200":
          description: Success!
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/GoodResponse"
        "400":
          description: Failure!!
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ErrorResponse"
      tags:
        - service1
  "/simple/{id}/{index}":
    get:
      operationId: getAttributeByIndex
      description: Get a simple thing's attribute.
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
            description: Which one.
        - name: index
          in: path
          required: true
          schema:
            type: integer
        - name: fries
          in: query
          required: false
          schema:
            type: boolean
            description: Do you want fries with that?
      responses:
        "200":
          description: Success!
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/GoodResponse"
      tags:
        - service1

components:
  schemas:
    GoodResponse:
      type: object
    ErrorResponse:
      type: object
    Thing:
      type: object
      description: The thing.
"""
)
@with_generated_code_import(".api.service1.get_simple_thing.sync", alias="get_simple_thing_sync")
@with_generated_code_import(".api.service1.post_simple_thing.sync", alias="post_simple_thing_sync")
@with_generated_code_import(".api.service1.get_attribute_by_index.sync", alias="get_attribute_by_index_sync")
class TestEndpointDocstrings:
    def test_description(self, get_simple_thing_sync):
        assert DocstringParser(get_simple_thing_sync).lines[0] == "Get a simple thing."

    def test_response_single_type(self, get_simple_thing_sync):
        assert DocstringParser(get_simple_thing_sync).get_section("Returns:") == [
            "GoodResponse",
        ]

    def test_response_union_type(self, post_simple_thing_sync):
        returns_line = DocstringParser(post_simple_thing_sync).get_section("Returns:")[0]
        assert returns_line in (
            "GoodResponse | ErrorResponse",
            "ErrorResponse | GoodResponse",
        )

    def test_request_body(self, post_simple_thing_sync):
        assert DocstringParser(post_simple_thing_sync).get_section("Args:") == ["body (Thing | Unset): The thing."]

    def test_params(self, get_attribute_by_index_sync):
        assert DocstringParser(get_attribute_by_index_sync).get_section("Args:") == [
            "id (str): Which one.",
            "index (int):",
            "fries (bool | Unset): Do you want fries with that?",
        ]
