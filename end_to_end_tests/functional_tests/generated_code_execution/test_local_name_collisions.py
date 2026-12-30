import pytest

from end_to_end_tests.functional_tests.helpers import (
    with_generated_client_fixture,
    with_generated_code_imports,
)


@with_generated_client_fixture(
    """
components:
  schemas:
    PropertyD:
      type: object
      properties:
        d: {"type": "string"}
        e: {"type": "string"}
    PropertyCls:
      type: object
      properties:
        cls: {"type": "string"}
    PropertyFieldDict:
      type: object
      properties:
        field_dict: {"type": "string"}
        e: {"type": "string"}
      additionalProperties: {"type": "string", "format": "date"}
"""
)
@with_generated_code_imports(".models.PropertyD", ".models.PropertyCls", ".models.PropertyFieldDict")
class TestPropertyNamesMatchingLocalVariables:
    @pytest.mark.parametrize(
        "model_name,data",
        [
            ("PropertyD", {"d": "1", "e": "2", "extra": 3}),
            ("PropertyCls", {"cls": "1", "extra": 3}),
            ("PropertyFieldDict", {"field_dict": "1", "e": "2", "extra": "2024-01-02"}),
        ],
    )
    def test_round_trip(self, request, model_name, data):
        model = request.getfixturevalue(model_name)
        assert model.from_dict(data).to_dict() == data
