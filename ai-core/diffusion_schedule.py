"""Deterministic variance-preserving diffusion schedule utilities."""
from __future__ import annotations
import math

def linear_beta_schedule(steps: int, beta_start: float = 1e-4, beta_end: float = 2e-2) -> dict:
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 2:
        raise ValueError("steps precisa ser inteiro >= 2.")
    if not (0 < beta_start < beta_end < 1):
        raise ValueError("Betas precisam satisfazer 0 < início < fim < 1.")
    betas = [beta_start + (beta_end-beta_start)*i/(steps-1) for i in range(steps)]
    alphas = [1.0-b for b in betas]
    cumulative=[]; product=1.0
    for a in alphas:
        product *= a
        cumulative.append(product)
    return {"betas":betas,"alphas":alphas,"alpha_bars":cumulative,"steps":steps}

def add_noise(clean, noise, timestep: int, schedule: dict):
    if timestep < 0 or timestep >= schedule["steps"]:
        raise ValueError("timestep fora do cronograma.")
    if len(clean) != len(noise):
        raise ValueError("clean e noise precisam ter o mesmo tamanho.")
    a = math.sqrt(schedule["alpha_bars"][timestep])
    b = math.sqrt(1.0-schedule["alpha_bars"][timestep])
    return [a*x+b*n for x,n in zip(clean,noise)]
