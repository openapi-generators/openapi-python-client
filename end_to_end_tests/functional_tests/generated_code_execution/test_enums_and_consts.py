from typing import Literal

import pytest

from end_to_end_tests.functional_tests.helpers import (
    assert_model_decode_encode,
    assert_model_property_type_hint,
    with_generated_client_fixture,
    with_generated_code_imports,
)


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: string
      enum: ["a", "B", "a23", "123", "1bc", "a Thing WIth spaces", ""]
    MyModel:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
        inlineEnumProp:
          type: string
          enum: ["a", "b"]
    MyModelWithRequired:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
      required: ["enumProp"]
"""
)
@with_generated_code_imports(
    ".models.MyEnum",
    ".models.MyModel",
    ".models.MyModelInlineEnumProp",
    ".models.MyModelWithRequired",
)
class TestStringEnumClass:
    @pytest.mark.parametrize(
        "expected_name,expected_value",
        [
            ("A", "a"),
            ("B", "B"),
            ("A23", "a23"),
            ("VALUE_3", "123"),
            ("VALUE_4", "1bc"),
            ("A_THING_WITH_SPACES", "a Thing WIth spaces"),
            ("VALUE_6", ""),
        ],
    )
    def test_enum_values(self, MyEnum, expected_name, expected_value):
        assert getattr(MyEnum, expected_name) == MyEnum(expected_value)

    def test_enum_prop_in_object(self, MyEnum, MyModel, MyModelInlineEnumProp):
        assert_model_decode_encode(MyModel, {"enumProp": "B"}, MyModel(enum_prop=MyEnum.B))
        assert_model_decode_encode(
            MyModel,
            {"inlineEnumProp": "a"},
            MyModel(inline_enum_prop=MyModelInlineEnumProp.A),
        )

    def test_type_hints(self, MyModel, MyModelWithRequired):
        optional_type = "MyEnum | Unset"
        assert_model_property_type_hint(MyModel, "enum_prop", optional_type)
        assert_model_property_type_hint(MyModelWithRequired, "enum_prop", "MyEnum")

    def test_invalid_values(self, MyModel):
        with pytest.raises(ValueError):
            MyModel.from_dict({"enumProp": "c"})
        with pytest.raises(ValueError):
            MyModel.from_dict({"enumProp": "A"})
        with pytest.raises(ValueError):
            MyModel.from_dict({"enumProp": 2})


@with_generated_client_fixture(
    """
components:
  schemas:
    MyStrEnum:
      type: string
      enum: ["a", "b", "c"]
      x-enum-varnames: [
        "One",
        "More than OnE",
        "not_quite_four"
      ]
"""
)
@with_generated_code_imports(
    ".models.MyStrEnum",
)
class TestStrEnumVarNameExtensions:
    @pytest.mark.parametrize(
        "expected_name,expected_value",
        [
            ("ONE", "a"),
            ("MORE_THAN_ON_E", "b"),
            ("NOT_QUITE_FOUR", "c"),
        ],
    )
    def test_enum_values(self, MyStrEnum, expected_name, expected_value):
        assert getattr(MyStrEnum, expected_name) == MyStrEnum(expected_value)


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: integer
      enum: [2, 3, -4]
    MyModel:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
        inlineEnumProp:
          type: string
          enum: [2, 3]
    MyModelWithRequired:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
      required: ["enumProp"]
"""
)
@with_generated_code_imports(
    ".models.MyEnum",
    ".models.MyModel",
    ".models.MyModelInlineEnumProp",
    ".models.MyModelWithRequired",
)
class TestIntEnumClass:
    @pytest.mark.parametrize(
        "expected_name,expected_value",
        [
            ("VALUE_2", 2),
            ("VALUE_3", 3),
            ("VALUE_NEGATIVE_4", -4),
        ],
    )
    def test_enum_values(self, MyEnum, expected_name, expected_value):
        assert getattr(MyEnum, expected_name) == MyEnum(expected_value)

    def test_enum_prop_in_object(self, MyEnum, MyModel, MyModelInlineEnumProp):
        assert_model_decode_encode(MyModel, {"enumProp": 2}, MyModel(enum_prop=MyEnum.VALUE_2))
        assert_model_decode_encode(
            MyModel,
            {"inlineEnumProp": 2},
            MyModel(inline_enum_prop=MyModelInlineEnumProp.VALUE_2),
        )

    def test_type_hints(self, MyModel, MyModelWithRequired):
        optional_type = "MyEnum | Unset"
        assert_model_property_type_hint(MyModel, "enum_prop", optional_type)
        assert_model_property_type_hint(MyModelWithRequired, "enum_prop", "MyEnum")

    def test_invalid_values(self, MyModel):
        with pytest.raises(ValueError):
            MyModel.from_dict({"enumProp": 5})
        with pytest.raises(ValueError):
            MyModel.from_dict({"enumProp": "a"})


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: integer
      enum: [2, 3, -4]
      x-enum-varnames: [
        "Two",
        "Three",
        "Negative Four"
      ]
"""
)
@with_generated_code_imports(
    ".models.MyEnum",
)
class TestIntEnumVarNameExtensions:
    @pytest.mark.parametrize(
        "expected_name,expected_value",
        [
            ("TWO", 2),
            ("THREE", 3),
            ("NEGATIVE_FOUR", -4),
        ],
    )
    def test_enum_values(self, MyEnum, expected_name, expected_value):
        assert getattr(MyEnum, expected_name) == MyEnum(expected_value)


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: string
      enum: ["a", "b"]
    MyEnumIncludingNull:
      type: ["string", "null"]
      enum: ["a", "b", null]
    MyNullOnlyEnum:
      enum: [null]
    MyModel:
      properties:
        nullableEnumProp:
          oneOf:
            - {"$ref": "#/components/schemas/MyEnum"}
            - type: "null"
        enumIncludingNullProp: {"$ref": "#/components/schemas/MyEnumIncludingNull"}
        nullOnlyEnumProp: {"$ref": "#/components/schemas/MyNullOnlyEnum"}
"""
)
@with_generated_code_imports(
    ".models.MyEnum",
    ".models.MyEnumIncludingNullType1",  # see comment in test_nullable_enum_prop
    ".models.MyModel",
)
class TestNullableEnums:
    def test_nullable_enum_prop(self, MyModel, MyEnum, MyEnumIncludingNullType1):
        # Note, MyEnumIncludingNullType1 should be named just MyEnumIncludingNull -
        # known bug: https://github.com/openapi-generators/openapi-python-client/issues/1120
        assert_model_decode_encode(MyModel, {"nullableEnumProp": "b"}, MyModel(nullable_enum_prop=MyEnum.B))
        assert_model_decode_encode(MyModel, {"nullableEnumProp": None}, MyModel(nullable_enum_prop=None))
        assert_model_decode_encode(
            MyModel,
            {"enumIncludingNullProp": "a"},
            MyModel(enum_including_null_prop=MyEnumIncludingNullType1.A),
        )
        assert_model_decode_encode(MyModel, {"enumIncludingNullProp": None}, MyModel(enum_including_null_prop=None))
        assert_model_decode_encode(MyModel, {"nullOnlyEnumProp": None}, MyModel(null_only_enum_prop=None))

    def test_type_hints(self, MyModel):
        expected_type = "MyEnum | None | Unset"
        assert_model_property_type_hint(MyModel, "nullable_enum_prop", expected_type)


@with_generated_client_fixture(
    """
openapi: 3.0.3
components:
  schemas:
    MyNullableEnum:
      type: string
      enum: ["a", "b"]
      nullable: true
    MyModel:
      properties:
        inlineNullableEnumProp:
          type: string
          enum: ["a", "b"]
          nullable: true
        refNullableEnumProp: {"$ref": "#/components/schemas/MyNullableEnum"}
"""
)
@with_generated_code_imports(
    ".models.MyModel",
    ".models.MyModelInlineNullableEnumPropType1",  # see comment in TestNullableEnums.test_nullable_enum_prop
    ".models.MyNullableEnumType1",
)
class TestNullableKeywordEnums:
    def test_nullable_keyword_on_enum(self, MyModel, MyModelInlineNullableEnumPropType1, MyNullableEnumType1):
        assert_model_decode_encode(
            MyModel,
            {"inlineNullableEnumProp": "a"},
            MyModel(inline_nullable_enum_prop=MyModelInlineNullableEnumPropType1.A),
        )
        assert_model_decode_encode(MyModel, {"inlineNullableEnumProp": None}, MyModel(inline_nullable_enum_prop=None))
        assert_model_decode_encode(
            MyModel, {"refNullableEnumProp": "b"}, MyModel(ref_nullable_enum_prop=MyNullableEnumType1.B)
        )
        assert_model_decode_encode(MyModel, {"refNullableEnumProp": None}, MyModel(ref_nullable_enum_prop=None))


@with_generated_client_fixture(
    """
openapi: 3.0.3
components:
  schemas:
    MyModel:
      properties:
        enumProp:
          type: string
          enum: ["a", "b"]
          nullable: true
""",
    config="literal_enums: true",
)
@with_generated_code_imports(".models.MyModel")
class TestNullableKeywordLiteralEnums:
    def test_nullable_keyword_on_enum(self, MyModel):
        assert_model_decode_encode(MyModel, {"enumProp": "a"}, MyModel(enum_prop="a"))
        assert_model_decode_encode(MyModel, {"enumProp": None}, MyModel(enum_prop=None))


@with_generated_client_fixture(
    """
components:
  schemas:
    MyModel:
      properties:
        mustBeErnest:
          const: Ernest
        mustBeThirty:
          const: 30
""",
)
@with_generated_code_imports(".models.MyModel")
class TestConst:
    def test_valid_string(self, MyModel):
        assert_model_decode_encode(
            MyModel,
            {"mustBeErnest": "Ernest"},
            MyModel(must_be_ernest="Ernest"),
        )

    def test_valid_int(self, MyModel):
        assert_model_decode_encode(
            MyModel,
            {"mustBeThirty": 30},
            MyModel(must_be_thirty=30),
        )

    def test_invalid_string(self, MyModel):
        with pytest.raises(ValueError):
            MyModel.from_dict({"mustBeErnest": "Jack"})

    def test_invalid_int(self, MyModel):
        with pytest.raises(ValueError):
            MyModel.from_dict({"mustBeThirty": 29})


# The following tests of literal enums use basically the same specs as the tests above, but
# the "literal_enums" option is enabled in the test configuration.


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: string
      enum: ["a", "A", "b"]
    MyModel:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
        inlineEnumProp:
          type: string
          enum: ["a", "b"]
    MyModelWithRequired:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
      required: ["enumProp"]
""",
    config="literal_enums: true",
)
@with_generated_code_imports(
    ".models.MyModel",
    ".models.MyModelWithRequired",
    ".models.MyEnum",
)
class TestStringLiteralEnum:
    def test_enum_prop(self, MyModel):
        assert_model_decode_encode(MyModel, {"enumProp": "a"}, MyModel(enum_prop="a"))
        assert_model_decode_encode(MyModel, {"enumProp": "A"}, MyModel(enum_prop="A"))
        assert_model_decode_encode(MyModel, {"inlineEnumProp": "a"}, MyModel(inline_enum_prop="a"))

    def test_type_hints(self, MyModel, MyModelWithRequired, MyEnum):
        optional_type = "MyEnum | Unset"
        assert_model_property_type_hint(MyModel, "enum_prop", optional_type)
        assert_model_property_type_hint(MyModelWithRequired, "enum_prop", "MyEnum")
        assert MyEnum == Literal["a", "A", "b"]

    def test_invalid_values(self, MyModel):
        with pytest.raises(TypeError):
            MyModel.from_dict({"enumProp": "c"})
        with pytest.raises(TypeError):
            MyModel.from_dict({"enumProp": 2})


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: integer
      enum: [2, 3, -4]
    MyModel:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
        inlineEnumProp:
          type: string
          enum: [2, 3]
    MyModelWithRequired:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
      required: ["enumProp"]
""",
    config="literal_enums: true",
)
@with_generated_code_imports(
    ".models.MyModel",
    ".models.MyModelWithRequired",
    ".models.MyEnum",
)
class TestIntLiteralEnum:
    def test_enum_prop(self, MyModel):
        assert_model_decode_encode(MyModel, {"enumProp": 2}, MyModel(enum_prop=2))
        assert_model_decode_encode(MyModel, {"enumProp": -4}, MyModel(enum_prop=-4))
        assert_model_decode_encode(MyModel, {"inlineEnumProp": 2}, MyModel(inline_enum_prop=2))

    def test_type_hints(self, MyModel, MyModelWithRequired, MyEnum):
        optional_type = "MyEnum | Unset"
        assert_model_property_type_hint(MyModel, "enum_prop", optional_type)
        assert_model_property_type_hint(MyModelWithRequired, "enum_prop", "MyEnum")
        assert MyEnum == Literal[2, 3, -4]

    def test_invalid_values(self, MyModel):
        with pytest.raises(TypeError):
            MyModel.from_dict({"enumProp": 4})
        with pytest.raises(TypeError):
            MyModel.from_dict({"enumProp": "a"})


@with_generated_client_fixture(
    """
components:
  schemas:
    MyEnum:
      type: string
      enum: ["a", "A"]
    MyEnumIncludingNull:
      type: ["string", "null"]
      enum: ["a", "b", null]
    MyNullOnlyEnum:
      enum: [null]
    MyModel:
      properties:
        enumProp: {"$ref": "#/components/schemas/MyEnum"}
        nullableEnumProp:
          oneOf:
            - {"$ref": "#/components/schemas/MyEnum"}
            - type: "null"
        enumIncludingNullProp: {"$ref": "#/components/schemas/MyEnumIncludingNull"}
        nullOnlyEnumProp: {"$ref": "#/components/schemas/MyNullOnlyEnum"}
""",
    config="literal_enums: true",
)
@with_generated_code_imports(".models.MyModel")
class TestNullableLiteralEnum:
    def test_nullable_enum_prop(self, MyModel):
        assert_model_decode_encode(MyModel, {"nullableEnumProp": "B"}, MyModel(nullable_enum_prop="B"))
        assert_model_decode_encode(MyModel, {"nullableEnumProp": None}, MyModel(nullable_enum_prop=None))
        assert_model_decode_encode(MyModel, {"enumIncludingNullProp": "a"}, MyModel(enum_including_null_prop="a"))
        assert_model_decode_encode(MyModel, {"enumIncludingNullProp": None}, MyModel(enum_including_null_prop=None))
        assert_model_decode_encode(MyModel, {"nullOnlyEnumProp": None}, MyModel(null_only_enum_prop=None))
