"""MLP binario propio. Las operaciones de la red usan solo Python estándar.

Índices: w1[neurona_oculta][entrada]; w2[neurona_oculta].
La salida es un único logit y su sigmoide. Se promedia BCE por lote.
"""
import math
import random
from copy import deepcopy


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def bce_logit(z, y):
    if y not in (0, 1):
        raise ValueError("La etiqueta debe ser 0 o 1")
    return max(z, 0.0) - y * z + math.log1p(math.exp(-abs(z)))


class MLP:
    def __init__(self, d=4, h=8, learning_rate=0.1, seed=17):
        if not isinstance(d, int) or not isinstance(h, int) or min(d, h) < 1:
            raise ValueError("d y h deben ser enteros positivos")
        if not math.isfinite(learning_rate) or learning_rate <= 0:
            raise ValueError("Tasa de aprendizaje inválida")
        self.d, self.h, self.lr, self.seed = d, h, learning_rate, seed
        rng = random.Random(seed)
        lim1, lim2 = math.sqrt(6 / (d + h)), math.sqrt(6 / (h + 1))
        self.w1 = [[rng.uniform(-lim1, lim1) for _ in range(d)] for _ in range(h)]
        self.b1 = [0.0] * h
        self.w2 = [rng.uniform(-lim2, lim2) for _ in range(h)]
        self.b2 = 0.0
        self.history = []

    def _check_x(self, x):
        if len(x) != self.d or not all(math.isfinite(v) for v in x):
            raise ValueError("Dimensiones o características no finitas")

    def forward(self, x):
        self._check_x(x)
        hidden = [math.tanh(sum(w * v for w, v in zip(row, x)) + b)
                  for row, b in zip(self.w1, self.b1)]
        z = sum(w * a for w, a in zip(self.w2, hidden)) + self.b2
        return hidden, z, sigmoid(z)

    def predict_proba(self, X):
        return [self.forward(x)[2] for x in X]

    def predict(self, X, threshold=0.5):
        if not 0 < threshold < 1:
            raise ValueError("Umbral fuera de (0,1)")
        return [int(p >= threshold) for p in self.predict_proba(X)]

    def loss(self, X, y):
        if len(X) != len(y) or not X:
            raise ValueError("Lote vacío o etiquetas incompatibles")
        return sum(bce_logit(self.forward(x)[1], t) for x, t in zip(X, y)) / len(y)

    def gradients(self, X, y):
        if len(X) != len(y) or not X:
            raise ValueError("Lote vacío o etiquetas incompatibles")
        gw1 = [[0.0] * self.d for _ in range(self.h)]
        gb1, gw2, gb2 = [0.0] * self.h, [0.0] * self.h, 0.0
        for x, t in zip(X, y):
            if t not in (0, 1):
                raise ValueError("Etiqueta inválida")
            a, _, p = self.forward(x)
            delta2 = p - t
            gb2 += delta2
            for j in range(self.h):
                gw2[j] += delta2 * a[j]
                delta1 = delta2 * self.w2[j] * (1.0 - a[j] ** 2)
                gb1[j] += delta1
                for k in range(self.d):
                    gw1[j][k] += delta1 * x[k]
        n = len(y)
        return {"w1": [[v / n for v in row] for row in gw1],
                "b1": [v / n for v in gb1], "w2": [v / n for v in gw2], "b2": gb2 / n}

    def step(self, g):
        # Todos los gradientes ya están calculados con los pesos anteriores.
        for j in range(self.h):
            for k in range(self.d):
                self.w1[j][k] -= self.lr * g["w1"][j][k]
            self.b1[j] -= self.lr * g["b1"][j]
            self.w2[j] -= self.lr * g["w2"][j]
        self.b2 -= self.lr * g["b2"]

    def state(self):
        return deepcopy({"w1": self.w1, "b1": self.b1, "w2": self.w2, "b2": self.b2})

    def load_state(self, state):
        for name, value in deepcopy(state).items():
            setattr(self, name, value)

    def fit(self, X, y, Xval=None, yval=None, epochs=200, batch_size=64, patience=25):
        if len(X) != len(y) or not X or epochs < 1 or batch_size < 1 or patience < 1:
            raise ValueError("Configuración de entrenamiento inválida")
        for x, t in zip(X, y):
            self._check_x(x)
            if t not in (0, 1):
                raise ValueError("Etiqueta inválida")
        if (Xval is None) != (yval is None):
            raise ValueError("Validación incompleta")
        rng = random.Random(self.seed + 1000)
        best_loss, stale, best_state = math.inf, 0, self.state()
        self.history = []
        for epoch in range(1, epochs + 1):
            order = list(range(len(y)))
            rng.shuffle(order)
            for start in range(0, len(y), batch_size):
                ids = order[start:start + batch_size]
                g = self.gradients([X[i] for i in ids], [y[i] for i in ids])
                self.step(g)
            train_loss = self.loss(X, y)
            val_loss = self.loss(Xval, yval) if Xval is not None else train_loss
            if not math.isfinite(train_loss + val_loss):
                raise ArithmeticError("Entrenamiento inestable")
            self.history.append({"epoch": epoch, "train_loss": train_loss, "validation_loss": val_loss})
            if val_loss < best_loss - 1e-7:
                best_loss, best_state, stale = val_loss, self.state(), 0
                self.best_epoch = epoch
            else:
                stale += 1
            if Xval is not None and stale >= patience:
                break
        self.load_state(best_state)
        self.best_validation_loss = best_loss
        return self


def gradient_check(epsilon=1e-5, atol=1e-7, rtol=1e-5):
    model = MLP(d=2, h=3, seed=5)
    X, y = [[0.2, -0.4], [0.7, 0.1]], [0, 1]
    g = model.gradients(X, y)
    checks = []
    for name in ("w1", "b1", "w2", "b2"):
        paths = ([(j, k) for j in range(model.h) for k in range(model.d)] if name == "w1"
                 else [(j,) for j in range(model.h)] if name != "b2" else [()])
        for path in paths:
            def get():
                v = getattr(model, name)
                for idx in path:
                    v = v[idx]
                return v
            def put(value):
                if not path:
                    setattr(model, name, value)
                else:
                    obj = getattr(model, name)
                    for idx in path[:-1]:
                        obj = obj[idx]
                    obj[path[-1]] = value
            old = get()
            put(old + epsilon)
            high = model.loss(X, y)
            put(old - epsilon)
            low = model.loss(X, y)
            put(old)
            numerical = (high - low) / (2 * epsilon)
            analytic = g[name]
            for idx in path:
                analytic = analytic[idx]
            error = abs(analytic - numerical)
            checks.append({"parameter": name + str(path), "analytic": analytic,
                           "numerical": numerical, "absolute_error": error,
                           "passed": error <= atol + rtol * max(abs(analytic), abs(numerical))})
    return {"epsilon": epsilon, "atol": atol, "rtol": rtol,
            "passed": all(c["passed"] for c in checks), "checks": checks,
            "max_absolute_error": max(c["absolute_error"] for c in checks)}
