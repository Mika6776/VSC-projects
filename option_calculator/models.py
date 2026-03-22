from dataclasses import dataclass
from typing import List


Tree = List[List[float]]


DISCOUNT_MODE_LABELS = {
    "excel": "Excel: exp(-r0 * dt)",
    "simple_local": "Локальный: 1 / (1 + r(i, j) * dt)",
    "cont_local": "Локальный: exp(-r(i, j) * dt)",
}

DISCOUNT_LABEL_TO_MODE = {
    label: mode for mode, label in DISCOUNT_MODE_LABELS.items()
}


@dataclass
class ModelInputs:
    n: int
    T: float
    r0: float
    sigma: float
    t: int
    k: int
    strike_1: float
    strike_2: float

    @property
    def dt(self) -> float:
        return self.T / self.n


@dataclass
class CalculationResult:
    u: float
    d: float
    p: float
    q: float
    rate_tree: Tree
    zcb_n_tree: Tree
    zcb_t_tree: Tree
    forward_price: float
    futures_tree: Tree
    option_tree_1: Tree
    option_tree_2: Tree
    option_price_1: float
    option_price_2: float
