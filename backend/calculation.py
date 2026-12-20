"""Deterministic arithmetic on values extracted by the model."""
from decimal import Decimal, DecimalException
from typing import Literal
from pydantic import BaseModel, Field

class Calculation(BaseModel):
    operation: Literal["sum","subtract","ratio","percent_change","average","convert"]
    values: list[float] = Field(min_length=1,max_length=50)
    unit: str
    source_pages: list[int]
    target_unit: str | None = None

UNITS = {"m":("length",Decimal("1")),"cm":("length",Decimal(".01")),
         "km":("length",Decimal("1000")),"g":("mass",Decimal(".001")),
         "kg":("mass",Decimal("1")),"L":("volume",Decimal("1")),
         "mL":("volume",Decimal(".001"))}

def calculation_result(spec: Calculation, evidence_pages: set[int]) -> tuple[str, str] | None:
    if not spec.source_pages or not set(spec.source_pages).issubset(evidence_pages):
        return None
    try:
        v=[Decimal(str(x)) for x in spec.values]
        if not all(x.is_finite() for x in v): return None
        op=spec.operation
        if op=="sum": result=sum(v)
        elif op=="average": result=sum(v)/len(v)
        elif op=="subtract" and len(v)==2: result=v[0]-v[1]
        elif op=="ratio" and len(v)==2: result=v[0]/v[1]
        elif op=="percent_change" and len(v)==2: result=(v[1]-v[0])/v[0]*100
        elif op=="convert" and len(v)==1:
            a,b=UNITS[spec.unit],UNITS[spec.target_unit]
            if a[0]!=b[0]: return None
            result=v[0]*a[1]/b[1]
        else: return None
        unit="%" if op=="percent_change" else spec.target_unit if op=="convert" else "" if op=="ratio" else spec.unit
        values=", ".join(str(x) for x in v)
        rounded = round(result, 2) if op == "percent_change" else result
        value = f"{rounded.normalize():f} {unit or ''}".strip()
        relation = "≈" if rounded != result else "="
        step = f"{op}({values}) {relation} {value} (pages {', '.join(map(str,spec.source_pages))})"
        return value, step
    except (DecimalException,KeyError,ValueError):
        return None

def calculate(spec: Calculation, evidence_pages: set[int]) -> str | None:
    result = calculation_result(spec, evidence_pages)
    return result[1] if result else None
