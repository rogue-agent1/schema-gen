#!/usr/bin/env python3
"""schema_gen: Generate random data from schema definitions."""
import random, string, sys

class Gen:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def from_schema(self, schema):
        t = schema.get("type", "any")
        if t == "integer":
            lo = schema.get("minimum", -1000)
            hi = schema.get("maximum", 1000)
            return self.rng.randint(lo, hi)
        if t == "number":
            lo = schema.get("minimum", -1000.0)
            hi = schema.get("maximum", 1000.0)
            return round(self.rng.uniform(lo, hi), 4)
        if t == "string":
            if "enum" in schema:
                return self.rng.choice(schema["enum"])
            n = self.rng.randint(schema.get("minLength", 1), schema.get("maxLength", 20))
            return "".join(self.rng.choices(string.ascii_lowercase, k=n))
        if t == "boolean":
            return self.rng.choice([True, False])
        if t == "array":
            n = self.rng.randint(schema.get("minItems", 0), schema.get("maxItems", 5))
            items_schema = schema.get("items", {"type": "integer"})
            return [self.from_schema(items_schema) for _ in range(n)]
        if t == "object":
            result = {}
            for key, sub in schema.get("properties", {}).items():
                result[key] = self.from_schema(sub)
            return result
        if t == "null":
            return None
        return None

    def many(self, schema, n=10):
        return [self.from_schema(schema) for _ in range(n)]

def test():
    g = Gen(seed=42)
    # Integer
    for _ in range(20):
        v = g.from_schema({"type": "integer", "minimum": 0, "maximum": 10})
        assert isinstance(v, int) and 0 <= v <= 10
    # String
    s = g.from_schema({"type": "string", "minLength": 5, "maxLength": 5})
    assert len(s) == 5
    # Enum
    for _ in range(10):
        v = g.from_schema({"type": "string", "enum": ["red", "blue"]})
        assert v in ("red", "blue")
    # Object
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer", "minimum": 0, "maximum": 100},
            "active": {"type": "boolean"},
        }
    }
    obj = g.from_schema(schema)
    assert isinstance(obj["name"], str)
    assert isinstance(obj["age"], int)
    assert isinstance(obj["active"], bool)
    # Array
    arr = g.from_schema({"type": "array", "items": {"type": "integer"}, "minItems": 3, "maxItems": 3})
    assert len(arr) == 3
    # Many
    items = g.many({"type": "integer"}, n=5)
    assert len(items) == 5
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: schema_gen.py test")
