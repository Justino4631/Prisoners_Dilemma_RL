import random

def joss(move_num:int, opponent_last_move:int) -> int:
    """ALMOST play the classic tit for tat strategy, occasionally defects"""

    if random.uniform(0, 1) < 0.1:
        return 0
    
    if move_num == 1:
        return 0
    else:
        return opponent_last_move