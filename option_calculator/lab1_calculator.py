import math

from .lab1_models import Lab1Inputs, Lab1Result, Tree


def build_stock_tree(inputs: Lab1Inputs, u: float, d: float) -> Tree:
    tree: Tree = []
    for time_index in range(inputs.n + 1):
        level = []
        for down_moves in range(time_index + 1):
            up_moves = time_index - down_moves
            price = inputs.S0 * (u ** up_moves) * (d ** down_moves)
            level.append(price)
        tree.append(level)
    return tree


def payoff(asset_price: float, strike: float, option_type: str) -> float:
    if option_type == "call":
        return max(asset_price - strike, 0.0)
    if option_type == "put":
        return max(strike - asset_price, 0.0)
    raise ValueError("Тип опциона должен быть 'call' или 'put'.")


def build_european_option_tree(
    stock_tree: Tree,
    inputs: Lab1Inputs,
    p: float,
    q: float,
    discount_factor: float,
) -> Tree:
    tree: Tree = [[] for _ in range(inputs.n + 1)]
    tree[inputs.n] = [
        payoff(price, inputs.strike, inputs.option_type) for price in stock_tree[inputs.n]
    ]

    for time_index in range(inputs.n - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            continuation = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            ) * discount_factor
            level.append(continuation)
        tree[time_index] = level

    return tree


def build_american_option_tree(
    stock_tree: Tree,
    inputs: Lab1Inputs,
    p: float,
    q: float,
    discount_factor: float,
) -> Tree:
    tree: Tree = [[] for _ in range(inputs.n + 1)]
    tree[inputs.n] = [
        payoff(price, inputs.strike, inputs.option_type) for price in stock_tree[inputs.n]
    ]

    for time_index in range(inputs.n - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            continuation = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            ) * discount_factor
            exercise = payoff(
                stock_tree[time_index][state_index],
                inputs.strike,
                inputs.option_type,
            )
            level.append(max(exercise, continuation))
        tree[time_index] = level

    return tree


def build_futures_tree(stock_tree: Tree, inputs: Lab1Inputs, p: float, q: float) -> Tree:
    tree: Tree = [[] for _ in range(inputs.n + 1)]
    tree[inputs.n] = stock_tree[inputs.n][:]

    for time_index in range(inputs.n - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            value = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            )
            level.append(value)
        tree[time_index] = level

    return tree


def build_american_futures_option_tree(
    futures_tree: Tree,
    inputs: Lab1Inputs,
    p: float,
    q: float,
    discount_factor: float,
) -> Tree:
    tree: Tree = [[] for _ in range(inputs.k + 1)]
    tree[inputs.k] = [
        payoff(price, inputs.strike, inputs.option_type) for price in futures_tree[inputs.k]
    ]

    for time_index in range(inputs.k - 1, -1, -1):
        level = []
        for state_index in range(time_index + 1):
            continuation = (
                p * tree[time_index + 1][state_index]
                + q * tree[time_index + 1][state_index + 1]
            ) * discount_factor
            exercise = payoff(
                futures_tree[time_index][state_index],
                inputs.strike,
                inputs.option_type,
            )
            level.append(max(exercise, continuation))
        tree[time_index] = level

    return tree


def calculate_lab1(inputs: Lab1Inputs) -> Lab1Result:
    _validate_inputs(inputs)

    dt = inputs.dt
    u = math.exp(inputs.sigma * math.sqrt(dt))
    d = 1.0 / u
    if abs(u - d) < 1e-12:
        raise ValueError("Волатильность sigma должна быть больше нуля для биномиальной модели.")

    c = math.exp(inputs.r * dt)
    p = (c - d) / (u - d)
    q = 1.0 - p

    if not (0.0 <= p <= 1.0):
        raise ValueError(
            "Риск-нейтральная вероятность p вышла за диапазон [0, 1]. "
            "Попробуйте изменить r, sigma, T или n."
        )

    discount_factor = math.exp(-inputs.r * dt)
    stock_tree = build_stock_tree(inputs, u, d)
    european_tree = build_european_option_tree(stock_tree, inputs, p, q, discount_factor)
    american_tree = build_american_option_tree(stock_tree, inputs, p, q, discount_factor)
    futures_tree = build_futures_tree(stock_tree, inputs, p, q)
    futures_option_tree = build_american_futures_option_tree(
        futures_tree,
        inputs,
        p,
        q,
        discount_factor,
    )

    return Lab1Result(
        u=u,
        d=d,
        c=c,
        p=p,
        q=q,
        stock_tree=stock_tree,
        european_tree=european_tree,
        american_tree=american_tree,
        futures_tree=futures_tree,
        futures_option_tree=futures_option_tree,
        european_price=european_tree[0][0],
        american_price=american_tree[0][0],
        futures_price=futures_tree[0][0],
        futures_option_price=futures_option_tree[0][0],
    )


def _validate_inputs(inputs: Lab1Inputs) -> None:
    if inputs.n <= 0:
        raise ValueError("n должно быть положительным.")
    if inputs.T <= 0:
        raise ValueError("T должно быть положительным.")
    if inputs.S0 <= 0:
        raise ValueError("S0 должно быть положительным.")
    if inputs.strike < 0:
        raise ValueError("Страйк E не может быть отрицательным.")
    if inputs.sigma < 0:
        raise ValueError("Волатильность sigma не может быть отрицательной.")
    if not (0 < inputs.k <= inputs.n):
        raise ValueError("Период экспирации k должен лежать в диапазоне от 1 до n.")
    if inputs.option_type not in {"call", "put"}:
        raise ValueError("Тип опциона должен быть call или put.")
