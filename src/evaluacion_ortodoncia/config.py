"""Configuración: rúbrica y parámetros. La fuente de verdad es rubrica/rubrica-clinica.json."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RUTA_RUBRICA = RAIZ / "rubrica" / "rubrica-clinica.json"
REGEX_EXPEDIENTE = r"^EXP-\d{4}-\d{4}$"  # ajustar al formato real del expediente


@dataclass(frozen=True)
class Rubrica:
    pesos: dict[str, int]
    fuentes: dict[str, str]
    dia_limite: int = 5
    dias_gracia: int = 2
    cobertura_nivel: dict[int, float] = field(default_factory=lambda: {4: 1.0, 3: 0.8, 2: 0.5})
    min_avances: int = 80
    min_objetivos: int = 40
    periodos_estancado: int = 3
    ajuste_maximo_profesor: int = 1


def cargar_rubrica(ruta: Path = RUTA_RUBRICA) -> Rubrica:
    d = json.loads(Path(ruta).read_text(encoding="utf-8"))
    r = d["reglas_auto"]
    pesos = {c["id"]: c["peso"] for c in d["criterios"]}
    if sum(pesos.values()) != 100:
        raise ValueError(f"Los pesos de la rúbrica deben sumar 100 (suman {sum(pesos.values())})")
    return Rubrica(
        pesos=pesos,
        fuentes={c["id"]: c["fuente"] for c in d["criterios"]},
        dia_limite=r.get("dia_limite", 5),
        dias_gracia=r["dias_gracia_C1"],
        cobertura_nivel={int(k): v for k, v in r["cobertura_nivel"].items()},
        min_avances=r["min_caracteres_avances"],
        min_objetivos=r["min_caracteres_objetivos"],
        periodos_estancado=r["periodos_sin_cambio_fase_alerta"],
        ajuste_maximo_profesor=r["ajuste_maximo_profesor"],
    )
