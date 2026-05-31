def friedman(opponent_has_defected:bool) -> int:
    """Play classic friedman strategy"""
    if opponent_has_defected:
        return 1
    else:
        return 0