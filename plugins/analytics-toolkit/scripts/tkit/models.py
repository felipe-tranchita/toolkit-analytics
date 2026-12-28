"""Métodos avanzados. Cada uno se valida contra una referencia simple y devuelve 'apto': 1 si se puede usar para decidir."""
import datetime
import math
import random
import re
import statistics

from .case import GateError
from .stats import _normal_cdf, _ranks, compare_means, compare_proportions

SEED = 42


# ---------- Causal

def _z(probability):
    low, high = -8.0, 8.0
    for _ in range(80):
        middle = (low + high) / 2
        low, high = (middle, high) if _normal_cdf(middle) < probability else (low, middle)
    return (low + high) / 2


def sample_size(base, effect, power=0.8, alpha=0.05):
    """Casos por grupo para detectar un cambio absoluto 'effect' desde la tasa 'base'."""
    other = base + effect
    if not (0 < base < 1 and 0 < other < 1) or effect == 0:
        raise GateError("Tamaño de muestra: la tasa base y la tasa con efecto deben estar entre 0 y 1")
    middle = (base + other) / 2
    top = _z(1 - alpha / 2) * math.sqrt(2 * middle * (1 - middle)) + _z(power) * math.sqrt(base * (1 - base) + other * (1 - other))
    return math.ceil(top ** 2 / effect ** 2)


def ab_test(rows, spec):
    groups = {r[spec["group_column"]]: r for r in rows}
    try:
        control, variant = (groups[g] for g in spec["groups"])
    except KeyError as error:
        raise GateError("Experimento: no existe el grupo {}".format(error))
    n0, n1, share = control[spec["total"]], variant[spec["total"]], spec.get("reparto", 0.5)
    result = compare_proportions(control[spec["success"]], n0, variant[spec["success"]], n1)
    expected = (n0 + n1) * share
    mismatch = 2 * (1 - _normal_cdf(abs(n1 - expected) / math.sqrt((n0 + n1) * share * (1 - share))))
    needed = sample_size(result["p1"], spec["efecto_minimo"])
    fit = mismatch >= 0.001 and min(n0, n1) >= needed
    return dict(result, p_reparto=mismatch, n_necesario=needed, efecto_minimo=spec["efecto_minimo"], apto=int(fit)), None


def _slope(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    spread = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in points) / spread if spread else 0.0


def diff_in_diff(rows, spec):
    """Antes y después con grupo de control. Cada unidad aporta un solo cambio, para no contar periodos como casos nuevos."""
    periods = sorted({r[spec["period"]] for r in rows})
    index, units = {p: i for i, p in enumerate(periods)}, {}
    for row in rows:
        unit = units.setdefault(row[spec["unit"]], {"group": row[spec["group_column"]], "points": []})
        unit["points"].append((row[spec["period"]], float(row[spec["column"]])))
    control, treated = spec["groups"]
    changes, slopes = {control: [], treated: []}, {control: [], treated: []}
    for unit in units.values():
        before = [(index[p], v) for p, v in unit["points"] if p < spec["inicio"]]
        after = [v for p, v in unit["points"] if p >= spec["inicio"]]
        if unit["group"] in changes and len(before) >= 2 and after:
            changes[unit["group"]].append(statistics.mean(after) - statistics.mean(v for _, v in before))
            slopes[unit["group"]].append(_slope(before))
    if min(len(v) for v in changes.values()) < 2:
        raise GateError("Antes y después: cada grupo necesita dos unidades con dos periodos previos y uno posterior")
    effect, trend = compare_means(changes[control], changes[treated]), compare_means(slopes[control], slopes[treated])
    fit = trend["p_value"] > 0.1 and min(len(v) for v in changes.values()) >= 5
    return {"cambio_control": effect["mean1"], "cambio_tratado": effect["mean2"], "diff": effect["diff"], "ci_low": effect["ci_low"], "ci_high": effect["ci_high"],
            "p_value": effect["p_value"], "n1": effect["n1"], "n2": effect["n2"], "p_tendencia_previa": trend["p_value"], "apto": int(fit)}, None


# ---------- Explicativo

def _invert(matrix):
    size = len(matrix)
    work = [list(row) + [float(i == j) for j in range(size)] for i, row in enumerate(matrix)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda r: abs(work[r][column]))
        if abs(work[pivot][column]) < 1e-9:
            raise GateError("Regresión: dos variables dicen lo mismo o una no cambia; quita una")
        work[column], work[pivot] = work[pivot], work[column]
        scale = work[column][column]
        work[column] = [v / scale for v in work[column]]
        for row in range(size):
            if row != column and work[row][column]:
                factor = work[row][column]
                work[row] = [a - factor * b for a, b in zip(work[row], work[column])]
    return [row[size:] for row in work]


def _weighted_gram(data, weights):
    size = len(data[0])
    return [[sum(w * r[i] * r[j] for r, w in zip(data, weights)) / len(data) for j in range(size)] for i in range(size)]


def _apply(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def _sigmoid(value):
    return 1 / (1 + math.exp(-max(min(value, 30), -30)))


def _fit(data, target, logistic):
    """(coeficientes, inversa de la información). Los datos llevan constante y variables estandarizadas."""
    n = len(data)
    if not logistic:
        inverse = _invert(_weighted_gram(data, [1] * n))
        return _apply(inverse, [sum(r[j] * y for r, y in zip(data, target)) / n for j in range(len(data[0]))]), inverse
    beta = [0.0] * len(data[0])
    for _ in range(50):
        chance = [_sigmoid(sum(b * v for b, v in zip(beta, r))) for r in data]
        inverse = _invert(_weighted_gram(data, [max(p * (1 - p), 1e-6) for p in chance]))
        step = _apply(inverse, [sum(r[j] * (y - p) for r, y, p in zip(data, target, chance)) / n for j in range(len(beta))])
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-7:
            return beta, inverse
    raise GateError("Regresión logística: no converge; una variable separa casi por completo los dos resultados")


def _standard(rows, names, reference=None):
    reference = reference or [(statistics.mean(r[n] for r in rows), statistics.pstdev([r[n] for r in rows]) or 1.0) for n in names]
    return [[1.0] + [(r[n] - m) / s for n, (m, s) in zip(names, reference)] for r in rows], reference


def _loss(target, predicted, logistic):
    if logistic:
        return [-math.log(max(p if y else 1 - p, 1e-12)) for y, p in zip(target, predicted)]
    return [(y - p) ** 2 for y, p in zip(target, predicted)]


def regression(rows, spec, logistic=False):
    names, y = spec["x"], spec["y"]
    clean = [{k: float(r[k]) for k in names + [y]} for r in rows if all(r[k] is not None for k in names + [y])]
    if len(clean) < max(30, 10 * len(names)):
        raise GateError("Regresión: se necesitan al menos 30 filas completas y 10 por variable; hay {}".format(len(clean)))
    target = [r[y] for r in clean]
    if logistic and set(target) != {0.0, 1.0}:
        raise GateError("Regresión logística: '{}' debe tener solo 0 y 1, con ambos presentes".format(y))
    data, reference = _standard(clean, names)
    beta, inverse = _fit(data, target, logistic)
    link = _sigmoid if logistic else (lambda v: v)
    errors = [t - link(sum(b * v for b, v in zip(beta, r))) for r, t in zip(data, target)]
    n, k = len(data), len(beta)
    # Errores estándar robustos: no suponen que la dispersión sea igual en todo el rango.
    middle = _weighted_gram(data, [e * e for e in errors])
    bread = [_apply(middle, column) for column in inverse]
    spread = [math.sqrt(max(sum(a * b for a, b in zip(inverse[j], bread[j])), 0) / n * n / (n - k)) for j in range(k)]
    correlations = _invert([[sum(r[i] * r[j] for r in data) / n for j in range(1, k)] for i in range(1, k)])
    # Validación cruzada: cinco partes que el modelo no ve, contra predecir siempre el promedio.
    order = list(range(n))
    random.Random(SEED).shuffle(order)
    model_loss, base_loss, wins, scores = 0.0, 0.0, 0, [0.0] * n
    for fold in range(5):
        test = set(order[fold::5])
        train_rows, test_index = [clean[i] for i in range(n) if i not in test], sorted(test)
        train_data, own = _standard(train_rows, names)
        fold_beta, _ = _fit(train_data, [r[y] for r in train_rows], logistic)
        test_data, _ = _standard([clean[i] for i in test_index], names, own)
        predicted, average = [link(sum(b * v for b, v in zip(fold_beta, r))) for r in test_data], statistics.mean(r[y] for r in train_rows)
        for i, p in zip(test_index, predicted):
            scores[i] = p
        actual = [target[i] for i in test_index]
        model, base = sum(_loss(actual, predicted, logistic)), sum(_loss(actual, [average] * len(actual), logistic))
        model_loss, base_loss, wins = model_loss + model, base_loss + base, wins + (model < base)
    improvement = 1 - model_loss / base_loss if base_loss else 0.0
    detail = []
    for j, name in enumerate(names, 1):
        scale = reference[j - 1][1]
        value, low, high = beta[j] / scale, (beta[j] - 1.96 * spread[j]) / scale, (beta[j] + 1.96 * spread[j]) / scale
        p_value = 2 * (1 - _normal_cdf(abs(beta[j] / spread[j]))) if spread[j] else 0.0
        detail.append([name] + ([math.exp(v) for v in (value, low, high)] if logistic else [value, low, high]) + [p_value, correlations[j - 1][j - 1]])
    adjusted, highest = {}, 0.0
    for rank, row in enumerate(sorted(detail, key=lambda r: r[4])):
        highest = max(highest, min(1.0, row[4] * (len(detail) - rank)))
        adjusted[row[0]] = highest
    summary = {"n": n, "mejora_validada": improvement, "pliegues_mejores": wins, "vif_maximo": max(r[5] for r in detail), "apto": int(improvement > 0 and wins >= 4 and min(adjusted.values()) < 0.05)}
    if logistic:
        positive, ranks = sum(target), _ranks(scores)
        summary["auc_validada"] = (sum(r for r, t in zip(ranks, target) if t) - positive * (positive - 1) / 2) / (positive * (n - positive))
        summary["eventos_por_variable"] = min(positive, n - positive) / len(names)
    summary["supuestos_ok"] = summary["vif_maximo"] < 5 and summary.get("eventos_por_variable", 10) >= 10
    return summary, {"columns": ["id", "razon_de_momios" if logistic else "coeficiente", "ci_low", "ci_high", "p_value", "vif", "p_ajustado"],
                     "rows": [r + [adjusted[r[0]]] for r in detail]}


# ---------- Segmentación

def _distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _nearest(point, centers):
    return min(range(len(centers)), key=lambda i: _distance(point, centers[i]))


def _kmeans(points, k, rng, starts=3):
    best = None
    for _ in range(starts):
        centers = [rng.choice(points)]
        while len(centers) < k:
            weights = [min(_distance(p, c) for c in centers) for p in points]
            centers.append(rng.choices(points, weights)[0] if sum(weights) else rng.choice(points))
        labels = None
        for _ in range(60):
            fresh = [_nearest(p, centers) for p in points]
            if fresh == labels:
                break
            labels = fresh
            for i in range(k):
                group = [p for p, l in zip(points, labels) if l == i]
                if group:
                    centers[i] = [statistics.fmean(c) for c in zip(*group)]
        inertia = sum(_distance(p, centers[l]) for p, l in zip(points, labels))
        if best is None or inertia < best[0]:
            best = (inertia, labels, centers)
    return best[1], best[2]


def _silhouette(points, labels):
    groups = {}
    for p, l in zip(points, labels):
        groups.setdefault(l, []).append(p)
    if len(groups) < 2:
        return -1.0
    total = 0.0
    for point, label in zip(points, labels):
        means = {l: sum(math.sqrt(_distance(point, q)) for q in g) / max(len(g) - (l == label), 1) for l, g in groups.items()}
        inside, outside = means.pop(label), min(means.values())
        total += (outside - inside) / max(inside, outside, 1e-12) if len(groups[label]) > 1 else 0
    return total / len(points)


def _rand_index(a, b):
    """Rand ajustado: 1 si dos agrupaciones coinciden, cerca de 0 si coinciden solo por azar."""
    def pairs(values):
        return sum(v * (v - 1) / 2 for v in values)
    cells, left, right = {}, {}, {}
    for x, y in zip(a, b):
        cells[x, y], left[x], right[y] = cells.get((x, y), 0) + 1, left.get(x, 0) + 1, right.get(y, 0) + 1
    both, rows, columns, everything = pairs(cells.values()), pairs(left.values()), pairs(right.values()), len(a) * (len(a) - 1) / 2
    expected, top = rows * columns / everything, (rows + columns) / 2
    return (both - expected) / (top - expected) if top != expected else 1.0


def _one_blob(points, rng):
    """Datos sin grupos: una sola nube con la misma dispersión y correlación que los reales."""
    size, n = len(points[0]), len(points)
    cov = [[sum(p[i] * p[j] for p in points) / n for j in range(size)] for i in range(size)]
    root = [[0.0] * size for _ in range(size)]
    for i in range(size):
        for j in range(i + 1):
            rest = cov[i][j] - sum(root[i][m] * root[j][m] for m in range(j))
            root[i][j] = math.sqrt(max(rest, 1e-9)) if i == j else rest / root[j][j]
    return [[sum(root[i][m] * noise[m] for m in range(i + 1)) for i in range(size)] for noise in ([rng.gauss(0, 1) for _ in range(size)] for _ in range(n))]


def kmeans(rows, spec):
    names, rng = spec["columns"], random.Random(SEED)
    clean = [[float(r[c]) for c in names] for r in rows if all(r[c] is not None for c in names)]
    if not 50 <= len(clean) <= 5000:
        raise GateError("Segmentos: usa entre 50 y 5000 filas completas; hay {}".format(len(clean)))
    logs = spec.get("log", [])
    values = [[math.log1p(v) if n in logs and v >= 0 else v for n, v in zip(names, row)] for row in clean]
    scale = [(statistics.fmean(c), statistics.pstdev(c)) for c in zip(*values)]
    if min(s for _, s in scale) == 0:
        raise GateError("Segmentos: una variable no cambia")
    for name, (mean, deviation), column in zip(names, scale, zip(*values)):
        if name not in logs and min(column) >= 0 and statistics.fmean(((v - mean) / deviation) ** 3 for v in column) > 2:
            raise GateError("Segmentos: '{}' tiene pocos valores muy altos que crearían grupos falsos; inclúyela en 'log'".format(name))
    points = [[(v - m) / s for v, (m, s) in zip(row, scale)] for row in values]
    sample = points if len(points) <= 200 else rng.sample(points, 200)
    options = [spec["k"]] if spec.get("k") else range(2, 7)
    quality = {k: _silhouette(sample, _kmeans(sample, k, rng)[0]) for k in options}
    k = max(quality, key=lambda i: quality[i])
    reach = [(min(c), max(c)) for c in zip(*sample)]
    empty = []
    for turn in range(12):
        fake = _one_blob(sample, rng) if turn % 2 else [[rng.uniform(*limits) for limits in reach] for _ in sample]
        empty.append(max(_silhouette(fake, _kmeans(fake, i, rng)[0]) for i in options))
    labels, centers = _kmeans(points, k, rng)
    agreement = []
    for _ in range(12):
        _, other = _kmeans(rng.choices(points, k=len(points)) if len(points) <= 1000 else rng.choices(points, k=1000), k, rng, 1)
        agreement.append(_rand_index(labels, [_nearest(p, other) for p in points]))
    groups = sorted(({"n": labels.count(i), "rows": [r for r, l in zip(clean, labels) if l == i]} for i in range(k)), key=lambda g: -g["n"])
    smallest, stability = groups[-1]["n"] / len(points), statistics.fmean(agreement)
    fit = quality[k] > max(empty) + 0.02 and stability >= 0.8 and smallest >= 0.05
    detail = [["segmento_{}".format(i), g["n"], g["n"] / len(points)] + [statistics.fmean(c) for c in zip(*g["rows"])] for i, g in enumerate(groups, 1)]
    return {"n": len(points), "k": k, "silueta": quality[k], "silueta_sin_grupos": max(empty), "estabilidad": stability, "parte_menor": smallest, "apto": int(fit)}, \
        {"columns": ["id", "n", "parte"] + ["media_" + c for c in names], "rows": detail}


def rfm(rows, spec):
    """Recencia, frecuencia y valor en quintiles. Es una regla de negocio, no un modelo: no lleva validación."""
    def score(column, reverse=False):
        ranks = _ranks([r[column] for r in rows])
        return [min(5, int((len(rows) - 1 - r if reverse else r) / len(rows) * 5) + 1) for r in ranks]
    if len(rows) < 25:
        raise GateError("RFM: se necesitan al menos 25 clientes")
    recent, often = score(spec["recencia"], True), score(spec["frecuencia"])
    groups = {}
    for row, r, f in zip(rows, recent, often):
        name = ("activos_frecuentes" if f >= 4 else "recientes_poco_frecuentes" if f <= 2 else "intermedios") if r >= 4 else \
            ("en_riesgo" if f >= 4 else "dormidos" if f <= 2 else "intermedios") if r <= 2 else "intermedios"
        groups.setdefault(name, []).append(row[spec["valor"]] or 0)
    total = sum(sum(v) for v in groups.values())
    detail = [[n, len(v), len(v) / len(rows), sum(v), sum(v) / total if total else None] for n, v in sorted(groups.items(), key=lambda g: -sum(g[1]))]
    return {"n": len(rows), "grupos": len(groups), "parte_mayor": detail[0][4]}, {"columns": ["id", "clientes", "parte_clientes", "valor", "parte_valor"], "rows": detail}


# ---------- Predictivo

def _seasonal_naive(series, horizon, season, _):
    return [series[-season + i % season] for i in range(horizon)]


def _seasonal_mean(series, horizon, season, cycles):
    return [statistics.fmean(series[-season * c + i % season] for c in range(1, min(cycles, len(series) // season) + 1)) for i in range(horizon)]


def _smoothing(series, horizon, season, options):
    """Suavizado exponencial aditivo con estacionalidad y tendencia amortiguada."""
    alpha, beta, gamma = options
    level, trend = statistics.fmean(series[:season]), 0.0
    seasonal = [v - level for v in series[:season]] if season > 1 else [0.0]
    for i, value in enumerate(series[season:] if season > 1 else series[1:]):
        previous, s = level, seasonal[i % season]
        level = alpha * (value - s) + (1 - alpha) * (level + 0.9 * trend)
        trend = beta * (level - previous) + (1 - beta) * 0.9 * trend
        seasonal[i % season] = gamma * (value - level) + (1 - gamma) * s if season > 1 else 0.0
    start, output, damp = len(series) - season if season > 1 else 0, [], 0.0
    for step in range(1, horizon + 1):
        damp += 0.9 ** step
        output.append(level + damp * trend + seasonal[(start + step - 1) % season])
    return output


CANDIDATES = {"ingenuo": (_seasonal_naive, [None]), "media_estacional": (_seasonal_mean, [3, 6]),
              "suavizado": (_smoothing, [(a, 0.0, g) for a in (0.1, 0.3, 0.6) for g in (0.05, 0.3)]),
              "suavizado_con_tendencia": (_smoothing, [(a, 0.1, g) for a in (0.1, 0.3, 0.6) for g in (0.05, 0.3)])}


def _future(periods, horizon):
    """Etiquetas siguientes. Rechaza huecos: un periodo ausente no es un cero."""
    if all(re.match(r"\d{4}-\d\d$", str(p)) for p in periods):
        months = [int(p[:4]) * 12 + int(p[5:]) - 1 for p in periods]
        if any(b - a != 1 for a, b in zip(months, months[1:])):
            raise GateError("Pronóstico: faltan meses en la serie")
        return ["{:04d}-{:02d}".format((months[-1] + i) // 12, (months[-1] + i) % 12 + 1) for i in range(1, horizon + 1)]
    try:
        days = [datetime.date.fromisoformat(str(p)) for p in periods]
    except ValueError:
        raise GateError("Pronóstico: 'time' debe ser AAAA-MM o AAAA-MM-DD")
    steps = {(b - a).days for a, b in zip(days, days[1:])}
    if len(steps) != 1 or min(steps) <= 0:
        raise GateError("Pronóstico: hay huecos o fechas repetidas en la serie; decide cómo tratarlos en la consulta")
    return [(days[-1] + datetime.timedelta(days=max(steps) * i)).isoformat() for i in range(1, horizon + 1)]


def _mae(actual, predicted):
    return statistics.fmean(abs(a - p) for a, p in zip(actual, predicted))


def forecast(rows, spec):
    """Elige con validación temporal y comprueba en un tramo final que no participó en la elección."""
    rows = sorted(rows, key=lambda r: str(r[spec["time"]]))
    horizon, season = int(spec["horizonte"]), int(spec.get("estacionalidad", 1))
    periods, series = [r[spec["time"]] for r in rows], [r[spec["column"]] for r in rows]
    if None in series:
        raise GateError("Pronóstico: la serie tiene valores vacíos")
    ahead, series = _future(periods, horizon), [float(v) for v in series]
    train, hidden = series[:-horizon], series[-horizon:]
    folds = min(6, (len(train) - max(2 * season, 8)) // horizon)
    if folds < 3:
        raise GateError("Pronóstico: historia corta; se necesitan {} periodos y hay {}".format(4 * horizon + max(2 * season, 8), len(series)))
    scores, residuals = {}, {}
    for name, (method, settings) in CANDIDATES.items():
        for setting in settings:
            errors = []
            for fold in range(folds, 0, -1):
                cut = len(train) - fold * horizon
                errors += [a - p for a, p in zip(train[cut:cut + horizon], method(train[:cut], horizon, season, setting))]
            scores[name, setting], residuals[name, setting] = statistics.fmean(abs(e) for e in errors), errors
    best, base = min(scores, key=lambda key: scores[key]), ("ingenuo", None)
    final = _mae(hidden, CANDIDATES[best[0]][0](train, horizon, season, best[1]))
    final_base = _mae(hidden, _seasonal_naive(train, horizon, season, None))
    sizes = sorted(abs(e) for e in residuals[best])
    margin = sizes[min(len(sizes) - 1, math.ceil(0.8 * (len(sizes) + 1)) - 1)]
    tested = CANDIDATES[best[0]][0](train, horizon, season, best[1])
    covered = statistics.fmean(abs(a - p) <= margin for a, p in zip(hidden, tested))
    # Debe ganar por un margen, en la mayoría de los tramos y también en el tramo oculto: ganar una vez puede ser suerte.
    def by_fold(key):
        return [statistics.fmean(abs(e) for e in residuals[key][i:i + horizon]) for i in range(0, folds * horizon, horizon)]
    wins = sum(a < b for a, b in zip(by_fold(best), by_fold(base)))
    fit = best != base and scores[best] <= 0.95 * scores[base] and wins >= 0.75 * folds and final <= 0.95 * final_base
    predicted = CANDIDATES[best[0]][0](series, horizon, season, best[1])
    floor = 0.0 if min(series) >= 0 else float("-inf")
    detail = [[p, "real", v, None, None, None] for p, v in list(zip(periods, series))[-max(4 * season, 3 * horizon):]]
    detail += [[p, "pronostico", max(v, floor), max(v, floor), max(v - margin, floor), v + margin] for p, v in zip(ahead, predicted)]
    return {"n": len(series), "metodo": best[0], "error_validacion": scores[best], "error_ingenuo_validacion": scores[base], "tramos_ganados": wins / folds, "error_final": final, "error_ingenuo_final": final_base,
            "mejora_final": 1 - final / final_base if final_base else 0.0, "cobertura_80": covered, "apto": int(fit)}, \
        {"columns": ["id", "serie", "valor", "pronostico", "bajo", "alto"], "rows": detail}


# ---------- Dimensionamiento de personal

def erlang_c(volume, handle_seconds, interval_minutes, agents, target_seconds):
    """(nivel de servicio, ocupación). Supone que nadie abandona la fila."""
    load = volume * handle_seconds / (interval_minutes * 60)
    if agents <= load:
        return 0.0, 1.0
    blocking = 1.0
    for number in range(1, agents + 1):
        blocking = load * blocking / (number + load * blocking)
    waiting = blocking / (1 - load / agents * (1 - blocking))
    return 1 - waiting * math.exp(-(agents - load) * target_seconds / handle_seconds), load / agents


def staffing(rows, spec):
    interval, rest = spec.get("intervalo_min", 60), spec["reductores"]
    if not (0 <= rest < 1 and 0 < spec["nivel_servicio"] < 1 and spec["duracion_seg"] > 0):
        raise GateError("Personal: revisa reductores, nivel_servicio (entre 0 y 1) y duracion_seg")
    detail = []
    for row in rows:
        if row[spec["volumen"]] is None:
            continue
        volume = row[spec["volumen"]] * spec.get("parte_intervalo", 1)
        agents = 1
        while True:
            level, busy = erlang_c(volume, spec["duracion_seg"], interval, agents, spec["espera_seg"])
            if level >= spec["nivel_servicio"] and busy <= spec.get("ocupacion_maxima", 1):
                break
            agents += 1
        detail.append([row[spec["group_column"]], volume, agents, math.ceil(agents / (1 - rest) - 1e-9), level, busy])
    if not detail:
        raise GateError("Personal: no hay intervalos con volumen")
    return {"n": len(detail), "agentes_maximo": max(d[2] for d in detail), "programados_maximo": max(d[3] for d in detail), "programados_promedio": statistics.fmean(d[3] for d in detail)}, \
        {"columns": ["id", "volumen", "agentes", "programados", "nivel_servicio", "ocupacion"], "rows": detail}


# Mismo formato que stats.METHODS.
METHODS = {
    "ab_test": (("group_column", "groups", "success", "total", "efecto_minimo"), ab_test),
    "diff_in_diff": (("group_column", "groups", "unit", "period", "inicio", "column"), diff_in_diff),
    "linear_regression": (("x", "y"), regression),
    "logistic_regression": (("x", "y"), lambda rows, s: regression(rows, s, True)),
    "kmeans": (("columns",), kmeans),
    "rfm": (("recencia", "frecuencia", "valor"), rfm),
    "forecast": (("time", "column", "horizonte"), forecast),
    "staffing": (("group_column", "volumen", "duracion_seg", "espera_seg", "nivel_servicio", "reductores"), staffing),
}
