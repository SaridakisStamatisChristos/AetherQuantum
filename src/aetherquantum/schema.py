import json
from importlib.resources import files
from functools import lru_cache
from jsonschema import Draft202012Validator,FormatChecker
from .errors import ValidationError

@lru_cache(maxsize=1)
def project_validator():
    schema=json.loads(files("aetherquantum").joinpath("schemas/project-v1.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema,format_checker=FormatChecker())

def validate_structure(document):
    error=next(project_validator().iter_errors(document),None)
    if error is not None:
        pointer="/"+"/".join(str(p).replace("~","~0").replace("/","~1") for p in error.absolute_path)
        raise ValidationError(pointer+": "+error.message[:500])
