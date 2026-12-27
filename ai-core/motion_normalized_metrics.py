"""Row-normalized confusion matrix for comparing class recall."""
from typing import Mapping


def normalized_confusion_matrix(metrics: Mapping[str, object]) -> dict[str, dict[str, float]]:
    matrix=metrics.get("confusion_matrix")
    if not isinstance(matrix,dict) or not matrix:
        raise ValueError("Matriz de confusão ausente.")
    result={}
    for actual,row in matrix.items():
        if not isinstance(actual,str) or not isinstance(row,dict) or not row:
            raise ValueError("Linha da matriz inválida.")
        values=list(row.values())
        if any(not isinstance(v,int) or isinstance(v,bool) or v < 0 for v in values):
            raise ValueError("Contagens inválidas.")
        total=sum(values)
        if total == 0:
            raise ValueError("Não é possível normalizar linha sem amostras.")
        result[actual]={str(predicted):count/total for predicted,count in sorted(row.items())}
    return result
