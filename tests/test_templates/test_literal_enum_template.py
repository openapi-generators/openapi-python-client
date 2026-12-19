from openapi_python_client.parser.properties import Class


def test_literal_enum_order_is_independent_of_set_iteration(env, literal_enum_property_factory):
    template = env.get_template("literal_enum.py.jinja")

    class_info = Class(name="Action", module_name="action")
    # Supply two possible iteration orders so the test does not depend on the hash seed.
    values = ["delete", "DETACH", "DELETE", "detach", "add"]
    enum = literal_enum_property_factory(class_info=class_info, values=values)
    reversed_enum = literal_enum_property_factory(class_info=class_info, values=values[::-1])

    rendered = template.render(enum=enum)

    assert rendered == template.render(enum=reversed_enum)
    assert "Action = Literal['add', 'DELETE', 'delete', 'DETACH', 'detach']" in rendered
