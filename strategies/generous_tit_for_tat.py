import random

def generous_tit_for_tat(move_num:int, opponent_last_move:int) -> int:
    """Play the generous tit for tat strategy"""
    if move_num == 1:
        return 0
    else:
        if opponent_last_move == 1:
            num = random.uniform(0, 1)
            if num < 0.1:
                return 0
            else: return 1
        else:
            return 0