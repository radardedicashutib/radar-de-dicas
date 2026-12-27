"""Validate an explicit label vocabulary and label-to-index mapping."""
from typing import Iterable


def build_label_schema(labels: Iterable[str]) -> dict[str, object]:
    values=list(labels)
    if not values or any(not isinstance(label,str) or not label.strip() for label in values):
        raise ValueError("Vocabulário precisa conter rótulos não vazios.")
    if len(values)!=len(set(values)):
        raise ValueError("Rótulos duplicados no vocabulário.")
    ordered=sorted(values)
    return {"schema_version":1,"labels":ordered,
            "label_to_index":{label:index for index,label in enumerate(ordered)}}


def validate_label_schema(schema: object) -> bool:
    if not isinstance(schema,dict) or schema.get("schema_version")!=1:
        return False
    labels=schema.get("labels"); mapping=schema.get("label_to_index")
    if not isinstance(labels,list) or not isinstance(mapping,dict):
        return False
    if any(not isinstance(x,str) or not x for x in labels) or labels!=sorted(set(labels)):
        return False
    return mapping=={label:index for index,label in enumerate(labels)}
