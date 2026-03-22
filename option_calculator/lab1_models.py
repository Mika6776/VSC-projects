from dataclasses import dataclass
from typing import List


Tree = List[List[float]]


OPTION_TYPE_LABELS = {
    "put": "Put",
    "call": "Call",
}

OPTION_LABEL_TO_TYPE = {
    label: option_type for option_type, label in OPTION_TYPE_LABELS.items()
}


@dataclass
class Lab1Inputs:
    n: int
    T: float
    S0: float
    r: float
    sigma: float
    strike: float
    k: int
    option_type: str

    @property
    def dt(self) -> float:
        return self.T / self.n


@dataclass
class Lab1Result:
    u: float
    d: float
    c: float
    p: float
    q: float
    stock_tree: Tree
    european_tree: Tree
    american_tree: Tree
    futures_tree: Tree
    futures_option_tree: Tree
    european_price: float
    american_price: float
    futures_price: float
    futures_option_price: float
