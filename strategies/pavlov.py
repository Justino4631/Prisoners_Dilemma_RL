def pavlov(last_move:int, last_payoff:int) -> int:
    """Play the pavlov strategy"""
    if last_move == -1: 
        return 0
    if last_payoff >= 3:
        return last_move
    else:
        match last_move:
            case 0:
                return 1
            case 1:
                return 0