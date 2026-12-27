"""Дизайн A/B-теста удержания: размер выборки, MDE, анализ и симуляция.

Эффект измеряем как снижение оттока: отток в контроле минус отток в тесте.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm


def sample_size(p_control: float, effect: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Клиентов в каждой группе для двустороннего z-теста долей."""
    p_test = p_control - effect
    variance = p_control * (1 - p_control) + p_test * (1 - p_test)
    z = norm.ppf(1 - alpha / 2) + norm.ppf(power)
    return int(np.ceil(z**2 * variance / effect**2))


def mde(p_control: float, n: int, alpha: float = 0.05, power: float = 0.8) -> float:
    """Минимальный эффект, который тест заметит при n клиентах в группе."""
    z = norm.ppf(1 - alpha / 2) + norm.ppf(power)

    def gap(effect):
        p_test = p_control - effect
        return z**2 * (p_control * (1 - p_control) + p_test * (1 - p_test)) / effect**2 - n

    return brentq(gap, 1e-4, p_control - 1e-6)


def analyze(churned_control, churned_test, n: int, alpha: float = 0.05):
    """Снижение оттока, границы ДИ и p-value. Принимает числа или массивы."""
    pc, pt = np.asarray(churned_control) / n, np.asarray(churned_test) / n
    effect = pc - pt
    pooled = (pc + pt) / 2
    p_value = 2 * norm.sf(np.abs(effect) / np.sqrt(2 * pooled * (1 - pooled) / n))
    margin = norm.ppf(1 - alpha / 2) * np.sqrt((pc * (1 - pc) + pt * (1 - pt)) / n)
    return effect, effect - margin, effect + margin, p_value


def simulate(p_control: float, effect: float, n: int, runs: int = 20_000, seed: int = 42):
    """Много раз «проводит» тест с известным эффектом и возвращает результаты анализа."""
    rng = np.random.default_rng(seed)
    return analyze(rng.binomial(n, p_control, runs), rng.binomial(n, p_control - effect, runs), n)
