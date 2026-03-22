import math

from .models import CalculationResult, ModelInputs, Tree


def build_rate_tree(inputs: ModelInputs, u: float, d: float) -> Tree:
    tree: Tree = []
    for time_index in range(inputs.n + 1):
        level = []
        for down_moves in range(time_index + 1):
            up_moves = time_index - down_moves
            rate = inputs.r0 * (u ** up_moves) * (d ** down_moves)
            level.append(rate)
        tree.append(level)
    return tree


def build_zcb_tree(
    rate_tree: Tree,
    maturity: int,
    p: float,
    q: float,
    dt: float,
    nominal: float = 1.0,
) -> Tree:
    tree: Tree = [[] for _ in range(maturity + 1)]
    tree[maturity] = [nominal] * (maturity + 1)

    for time_index in range(maturity - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            discount = 1.0 + rate_tree[time_index][state_index] * dt
            if discount <= 0:
                raise ValueError("На одном из шагов получилось неположительное значение 1 + r * dt.")
            expected_value = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            )
            level.append(expected_value / discount)
        tree[time_index] = level

    return tree


def build_futures_tree(zcb_tree: Tree, k: int, p: float, q: float) -> Tree:
    tree: Tree = [[] for _ in range(k + 1)]
    tree[k] = zcb_tree[k][:]

    for time_index in range(k - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            value = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            )
            level.append(value)
        tree[time_index] = level

    return tree


def option_discount_factor(
    mode: str,
    inputs: ModelInputs,
    rate_tree: Tree,
    time_index: int,
    state_index: int,
) -> float:
    if mode == "excel":
        return math.exp(-inputs.r0 * inputs.dt)
    if mode == "simple_local":
        discount = 1.0 + rate_tree[time_index][state_index] * inputs.dt
        if discount <= 0:
            raise ValueError("Для опциона получилось неположительное значение 1 + r * dt.")
        return 1.0 / discount
    if mode == "cont_local":
        return math.exp(-rate_tree[time_index][state_index] * inputs.dt)
    raise ValueError("Неизвестный режим дисконта опциона.")


def build_american_call_tree(
    futures_tree: Tree,
    rate_tree: Tree,
    inputs: ModelInputs,
    strike: float,
    discount_mode: str,
    p: float,
    q: float,
) -> Tree:
    tree: Tree = [[] for _ in range(inputs.k + 1)]
    tree[inputs.k] = [max(value - strike, 0.0) for value in futures_tree[inputs.k]]

    for time_index in range(inputs.k - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            continuation = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            )
            continuation *= option_discount_factor(
                discount_mode,
                inputs,
                rate_tree,
                time_index,
                state_index,
            )
            exercise = max(futures_tree[time_index][state_index] - strike, 0.0)
            level.append(max(exercise, continuation))
        tree[time_index] = level

    return tree


def calculate_model(inputs: ModelInputs, discount_mode: str) -> CalculationResult:
    _validate_inputs(inputs)

    dt = inputs.dt
    u = math.exp(inputs.sigma * math.sqrt(dt))
    d = 1.0 / u
    if abs(u - d) < 1e-12:
        raise ValueError("Волатильность sigma должна быть больше нуля для биномиальной модели.")
    p = (math.exp(inputs.r0 * dt) - d) / (u - d)
    q = 1.0 - p

    if not (0.0 <= p <= 1.0):
        raise ValueError(
            "Риск-нейтральная вероятность p вышла за диапазон [0, 1]. "
            "Попробуйте уменьшить sigma, T/n или изменить r0."
        )

    rate_tree = build_rate_tree(inputs, u, d)
    zcb_n_tree = build_zcb_tree(rate_tree, inputs.n, p, q, dt)
    zcb_t_tree = build_zcb_tree(rate_tree, inputs.t, p, q, dt)
    futures_tree = build_futures_tree(zcb_n_tree, inputs.k, p, q)
    option_tree_1 = build_american_call_tree(
        futures_tree,
        rate_tree,
        inputs,
        inputs.strike_1,
        discount_mode,
        p,
        q,
    )
    option_tree_2 = build_american_call_tree(
        futures_tree,
        rate_tree,
        inputs,
        inputs.strike_2,
        discount_mode,
        p,
        q,
    )

    forward_price = zcb_n_tree[0][0] / zcb_t_tree[0][0]

    return CalculationResult(
        u=u,
        d=d,
        p=p,
        q=q,
        rate_tree=rate_tree,
        zcb_n_tree=zcb_n_tree,
        zcb_t_tree=zcb_t_tree,
        forward_price=forward_price,
        futures_tree=futures_tree,
        option_tree_1=option_tree_1,
        option_tree_2=option_tree_2,
        option_price_1=option_tree_1[0][0],
        option_price_2=option_tree_2[0][0],
    )


def _validate_inputs(inputs: ModelInputs) -> None:
    if inputs.n <= 0:
        raise ValueError("n должно быть положительным.")
    if inputs.T <= 0:
        raise ValueError("T должно быть положительным.")
    if not (0 < inputs.t <= inputs.n):
        raise ValueError("Период экспирации форварда t должен лежать в диапазоне от 1 до n.")
    if not (0 < inputs.k <= inputs.n):
        raise ValueError("Период экспирации фьючерса k должен лежать в диапазоне от 1 до n.")
    if inputs.r0 < 0:
        raise ValueError("Начальная ставка r0 не может быть отрицательной.")
    if inputs.sigma < 0:
        raise ValueError("Волатильность sigma не может быть отрицательной.")
    if inputs.strike_1 < 0 or inputs.strike_2 < 0:
        raise ValueError("Страйк не может быть отрицательным.")
