"""Summarize class coverage across train/validation/test partitions."""
from collections import Counter
from typing import Iterable, Mapping


def build_split_report(examples: Iterable[Mapping[str, object]]) -> dict[str, object]:
    rows=list(examples)
    names=("train","validation","test")
    result={}
    for name in names:
        selected=[row for row in rows if row.get("split")==name]
        counts=Counter(row.get("label") for row in selected if isinstance(row.get("label"),str))
        result[name]={"sample_count":len(selected),"class_counts":dict(sorted(counts.items())),
                      "classes_missing_from_split":[],
                      "group_count":len({row.get("group_id") for row in selected if row.get("group_id")})}
    all_classes={row.get("label") for row in rows if isinstance(row.get("label"),str)}
    for name in names:
        result[name]["classes_missing_from_split"]=sorted(all_classes-set(result[name]["class_counts"]))
    return {"split_reports":result,"all_classes":sorted(all_classes),
            "complete_class_coverage":all(not result[n]["classes_missing_from_split"] for n in names)}
