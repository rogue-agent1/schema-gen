#!/usr/bin/env python3
"""Generate JSON Schema from example JSON data."""
import sys, json

def infer_schema(obj, required=True):
    if obj is None: return {'type': 'null'}
    if isinstance(obj, bool): return {'type': 'boolean'}
    if isinstance(obj, int): return {'type': 'integer'}
    if isinstance(obj, float): return {'type': 'number'}
    if isinstance(obj, str):
        s = {'type': 'string'}
        if len(obj) > 0:
            import re
            if re.match(r'^\d{4}-\d{2}-\d{2}', obj): s['format'] = 'date-time' if 'T' in obj else 'date'
            elif re.match(r'^[^@]+@[^@]+\.[^@]+$', obj): s['format'] = 'email'
            elif re.match(r'^https?://', obj): s['format'] = 'uri'
        return s
    if isinstance(obj, list):
        if not obj: return {'type': 'array', 'items': {}}
        item_schemas = [infer_schema(item) for item in obj]
        return {'type': 'array', 'items': item_schemas[0]}
    if isinstance(obj, dict):
        props = {}
        for k, v in obj.items():
            props[k] = infer_schema(v)
        schema = {'type': 'object', 'properties': props}
        if required: schema['required'] = list(obj.keys())
        return schema
    return {}

def generate(data):
    schema = {'$schema': 'https://json-schema.org/draft/2020-12/schema'}
    schema.update(infer_schema(data))
    return schema

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        data = json.load(open(sys.argv[1]))
    else:
        data = json.load(sys.stdin)
    schema = generate(data)
    print(json.dumps(schema, indent=2))
