from end_to_end_tests.functional_tests.helpers import (
    assert_bad_schema,
    inline_spec_should_fail,
    with_generated_client_fixture,
)


@with_generated_client_fixture(
    """
components:
  schemas:
    UnionWithInvalidReference:
      anyOf:
        - $ref: "#/components/schemas/DoesntExist"
    UnionWithInvalidDefault:
      type: ["number", "integer"]
      default: aaa
    UnionWithMalformedVariant:
      anyOf:
        - type: string
        - type: array  # invalid because no items
"""
)
class TestUnionInvalidSchemas:
    def test_invalid_reference(self, generated_client):
        assert_bad_schema(generated_client, "UnionWithInvalidReference", "Could not find reference")

    def test_invalid_default(self, generated_client):
        assert_bad_schema(generated_client, "UnionWithInvalidDefault", "Invalid int value: aaa")

    def test_invalid_property(self, generated_client):
        assert_bad_schema(generated_client, "UnionWithMalformedVariant", "Invalid property in union")


def test_date_in_mixed_header_union_is_not_allowed():
    result = inline_spec_should_fail(
        """
paths:
  /events:
    get:
      parameters:
        - name: X-Since
          in: header
          schema:
            anyOf:
              - {type: string, format: date-time}
              - {type: string}
      responses:
        "200": {description: OK}
""",
        extra_args=["--fail-on-warning"],
    )
    assert "is not allowed in header" in result.stderr
