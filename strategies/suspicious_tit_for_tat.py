def suspicious_tit_for_tat(move_num:int, opponent_last_move:int) -> int:
    """Play the suspicious tit for tat strategy"""
    if move_num == 1:
        return 1
    else:
        return opponent_last_move