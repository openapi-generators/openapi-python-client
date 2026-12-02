from uuid import UUID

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
    Child:
      type: object
      required: [id]
      properties:
        id: {type: string, format: uuid}
    Thing:
      type: object
      required: [child]
      properties:
        child:
          anyOf:
            - $ref: "#/components/schemas/Child"
            - type: "null"
    OptionalThing:
      type: object
      properties:
        child:
          oneOf:
            - type: "null"
            - $ref: "#/components/schemas/Child"
    MixedThing:
      type: object
      required: [child]
      properties:
        child:
          anyOf:
            - $ref: "#/components/schemas/Child"
            - type: "null"
            - type: string
"""
)
@with_generated_code_imports(".models.Child", ".models.Thing", ".models.OptionalThing", ".models.MixedThing")
class TestNullableModel:
    def test_valid_nullable_models_round_trip(self, Child, Thing, OptionalThing, MixedThing):
        value = UUID("89d81c74-f6f5-46d6-a9d5-6dbc084d04aa")
        for model in (Thing, OptionalThing, MixedThing):
            assert_model_decode_encode(model, {"child": {"id": str(value)}}, model(child=Child(id=value)))
            assert_model_decode_encode(model, {"child": None}, model(child=None))
        assert_model_decode_encode(OptionalThing, {}, OptionalThing())
        assert_model_decode_encode(MixedThing, {"child": "external"}, MixedThing(child="external"))
        assert_model_property_type_hint(Thing, "child", "Child | None")
        assert_model_property_type_hint(OptionalThing, "child", "Child | None | Unset")

    @pytest.mark.parametrize(
        ("child", "error"),
        [({}, KeyError), ({"id": "invalid"}, ValueError), ("external", TypeError), (7, TypeError)],
    )
    def test_invalid_nested_model_raises(self, Thing, OptionalThing, child, error):
        for model in (Thing, OptionalThing):
            with pytest.raises(error):
                model.from_dict({"child": child})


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
