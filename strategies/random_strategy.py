import random

def random_strategy() -> int:
    """Return a random choice of whether to cooperate or defect"""
    return random.choice([0, 1])