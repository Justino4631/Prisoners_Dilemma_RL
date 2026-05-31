import random

def simple_zd_extortionate(last_move:int, opponent_last_move:int) -> int:
    """Play the simple zero determinant extortionate strategy"""
    n = random.uniform(0, 1)

    if last_move == 0 and opponent_last_move == 0:
        if n < 0.99:
            return 0
        else:
            return 1
    elif last_move == 0 and opponent_last_move == 1:
        if n < 0.01:
            return 0
        else:
            return 1
    elif last_move == 1 and opponent_last_move == 0:
        if n < 0.74:
            return 0
        else:
            return 1
    else:
        return 1