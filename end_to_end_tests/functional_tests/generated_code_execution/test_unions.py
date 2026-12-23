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
    StringOrInt:
      type: ["string", "integer"]
    MyModel:
      type: object
      properties:
        stringOrIntProp:
          type: ["string", "integer"]
"""
)
@with_generated_code_imports(
    ".models.MyModel",
)
class TestSimpleTypeList:
    def test_decode_encode(self, MyModel):
        assert_model_decode_encode(MyModel, {"stringOrIntProp": "a"}, MyModel(string_or_int_prop="a"))
        assert_model_decode_encode(MyModel, {"stringOrIntProp": 1}, MyModel(string_or_int_prop=1))

    def test_type_hints(self, MyModel):
        assert_model_property_type_hint(MyModel, "string_or_int_prop", "int | str | Unset")


@with_generated_client_fixture(
    """
components:
  schemas:
    ThingA:
      type: object
      properties:
        propA: { type: "string" }
      required: ["propA"]
    ThingB:
      type: object
      properties:
        propB: { type: "string" }
      required: ["propB"]
    ThingAOrB:
      oneOf:
        - $ref: "#/components/schemas/ThingA"
        - $ref: "#/components/schemas/ThingB"
    ModelWithUnion:
      type: object
      properties:
        thing: {"$ref": "#/components/schemas/ThingAOrB"}
        thingOrString:
          oneOf:
            - $ref: "#/components/schemas/ThingA"
            - type: string
    ModelWithRequiredUnion:
      type: object
      properties:
        thing: {"$ref": "#/components/schemas/ThingAOrB"}
      required: ["thing"]
    ModelWithNestedUnion:
      type: object
      properties:
        thingOrValue:
          oneOf:
            - "$ref": "#/components/schemas/ThingAOrB"
            - oneOf:
              - type: string
              - type: number
    ModelWithUnionOfOne:
      type: object
      properties:
        thing:
          oneOf:
            - $ref: "#/components/schemas/ThingA"
        requiredThing:
          oneOf:
            - $ref: "#/components/schemas/ThingA"
      required: ["requiredThing"]
"""
)
@with_generated_code_imports(
    ".models.ThingA",
    ".models.ThingB",
    ".models.ModelWithUnion",
    ".models.ModelWithRequiredUnion",
    ".models.ModelWithNestedUnion",
    ".models.ModelWithUnionOfOne",
)
class TestOneOf:
    def test_disambiguate_objects_via_required_properties(self, ThingA, ThingB, ModelWithUnion):
        assert_model_decode_encode(
            ModelWithUnion,
            {"thing": {"propA": "x"}},
            ModelWithUnion(thing=ThingA(prop_a="x")),
        )
        assert_model_decode_encode(
            ModelWithUnion,
            {"thing": {"propB": "x"}},
            ModelWithUnion(thing=ThingB(prop_b="x")),
        )

    def test_disambiguate_object_and_non_object(self, ThingA, ModelWithUnion):
        assert_model_decode_encode(
            ModelWithUnion,
            {"thingOrString": {"propA": "x"}},
            ModelWithUnion(thing_or_string=ThingA(prop_a="x")),
        )
        assert_model_decode_encode(
            ModelWithUnion,
            {"thingOrString": "x"},
            ModelWithUnion(thing_or_string="x"),
        )

    def test_disambiguate_nested_union(self, ThingA, ThingB, ModelWithNestedUnion):
        assert_model_decode_encode(
            ModelWithNestedUnion,
            {"thingOrValue": {"propA": "x"}},
            ModelWithNestedUnion(thing_or_value=ThingA(prop_a="x")),
        )
        assert_model_decode_encode(
            ModelWithNestedUnion,
            {"thingOrValue": 3},
            ModelWithNestedUnion(thing_or_value=3),
        )

    def test_type_hints(self, ModelWithUnion, ModelWithRequiredUnion, ModelWithUnionOfOne, ThingA):
        assert_model_property_type_hint(
            ModelWithUnion,
            "thing",
            "ThingA | ThingB | Unset",
        )
        assert_model_property_type_hint(
            ModelWithRequiredUnion,
            "thing",
            "ThingA | ThingB",
        )
        assert_model_property_type_hint(ModelWithUnionOfOne, "thing", "ThingA | Unset")
        assert_model_property_type_hint(ModelWithUnionOfOne, "required_thing", "ThingA")


@with_generated_client_fixture(
    """
paths:
  /upload:
    post:
      operationId: upload
      requestBody:
        content:
          multipart/form-data:
            schema:
              $ref: "#/components/schemas/UploadRequest"
      responses:
        "200": {description: OK}
components:
  schemas:
    Thing:
      type: object
      properties:
        propA: { type: "string" }
      required: ["propA"]
    MyModel:
      type: object
      properties:
        constOrConst:
          oneOf: [{const: "a"}, {const: "b"}]
        constOrInt:
          anyOf: [{const: "auto"}, {type: "integer"}]
        constOrThing:
          anyOf: [{const: "none"}, {$ref: "#/components/schemas/Thing"}]
        thingOrFloatConst:
          anyOf: [{$ref: "#/components/schemas/Thing"}, {const: 2.0}]
        thingOrIntConst:
          anyOf: [{$ref: "#/components/schemas/Thing"}, {const: 2}]
        constOrNull:
          anyOf: [{const: "x"}, {type: "null"}]
        onlyNull:
          anyOf: [{type: "null"}]
    UploadRequest:
      type: object
      properties:
        constOrInt:
          anyOf: [{const: "auto"}, {type: "integer"}]
"""
)
@with_generated_code_imports(
    ".models.MyModel",
    ".models.Thing",
    ".models.UploadRequest",
)
class TestConstInUnion:
    def test_decode_encode_variants_after_const(self, MyModel, Thing):
        assert_model_decode_encode(MyModel, {"constOrConst": "a"}, MyModel(const_or_const="a"))
        assert_model_decode_encode(MyModel, {"constOrConst": "b"}, MyModel(const_or_const="b"))
        assert_model_decode_encode(MyModel, {"constOrInt": "auto"}, MyModel(const_or_int="auto"))
        assert_model_decode_encode(MyModel, {"constOrInt": 5}, MyModel(const_or_int=5))
        assert_model_decode_encode(MyModel, {"constOrThing": "none"}, MyModel(const_or_thing="none"))
        assert_model_decode_encode(MyModel, {"constOrThing": {"propA": "x"}}, MyModel(const_or_thing=Thing(prop_a="x")))
        assert MyModel.from_dict({"thingOrFloatConst": 2}).thing_or_float_const == 2
        assert MyModel.from_dict({"thingOrIntConst": 2.0}).thing_or_int_const == 2

    def test_nullable_const(self, MyModel):
        assert_model_decode_encode(MyModel, {"constOrNull": "x"}, MyModel(const_or_null="x"))
        assert_model_decode_encode(MyModel, {"constOrNull": None}, MyModel(const_or_null=None))
        with pytest.raises(ValueError):
            MyModel.from_dict({"constOrNull": "y"})

    def test_only_null(self, MyModel):
        assert_model_decode_encode(MyModel, {"onlyNull": None}, MyModel(only_null=None))
        assert MyModel.from_dict({"onlyNull": "x"}).to_dict() == {"onlyNull": "x"}

    def test_multipart(self, UploadRequest):
        assert UploadRequest(const_or_int="auto").to_multipart() == [("constOrInt", (None, "auto", "text/plain"))]
        assert UploadRequest(const_or_int=5).to_multipart() == [("constOrInt", (None, b"5", "text/plain"))]
