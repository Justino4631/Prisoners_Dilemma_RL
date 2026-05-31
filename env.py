import gymnasium as gym
from gymnasium import spaces
import numpy as np
from typing import Callable, Optional

PAYOFF = {
    (0, 0): 3,
    (0, 1): 0,
    (1, 0): 5,
    (1, 1): 1,
}

class PrisonersDilemmaEnv(gym.Env):

    def __init__(self, strategy: Callable, n_rounds: int = 200, render_mode: Optional[str] = None) -> None:
        super().__init__()
        self.strategy = strategy
        self.n_rounds = n_rounds
        self.render_mode = render_mode

        self.action_space = spaces.Discrete(2)
        self.observation_space = spaces.Box(
            low=np.array([-1.0, -1.0, 0.0, 0.0, 0.0], dtype=np.float32),
            high=np.array([ 1.0,  1.0, 1.0, 1.0, 1.0], dtype=np.float32),
        )

        self._move_num = 0
        self._agent_last_move = -1
        self._opp_last_move = -1
        self._agent_last_payoff = 0
        self._opp_last_payoff = 0
        self._total_payoff = 0.0
        self._opp_total_payoff = 0.0
        self._coop_count = 0
        self.has_agent_defected = False

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self._move_num = 0
        self._agent_last_move = -1
        self._opp_last_move = -1
        self._agent_last_payoff = 0
        self._opp_last_payoff = 0
        self._total_payoff = 0.0
        self._opp_total_payoff = 0.0
        self._coop_count = 0
        self.has_agent_defected = False
        return self._obs(), {}

    def step(self, action: int):
        self._move_num += 1
        agent_move = int(action)

        match self.strategy.__name__:
            case "always_cooperate" | "always_defect" | "random_strategy":
                opp_move = self.strategy()
            case "tit_for_tat" | "suspicious_tit_for_tat" | "generous_tit_for_tat" | "joss":
                opp_move = self.strategy(self._move_num, self._agent_last_move)
            case "friedman":
                opp_move = self.strategy(self.has_agent_defected)
            case "pavlov":
                opp_move = self.strategy(self._opp_last_move, self._opp_last_payoff)
            case "simple_zd_extortionate":
                opp_move = self.strategy(self._opp_last_move, self._agent_last_move)
            case _:
                raise ValueError(f"Unknown strategy: '{self.strategy.__name__}'")

        if agent_move == 1:
            self.has_agent_defected = True

        agent_payoff = PAYOFF[(agent_move, opp_move)]
        opp_payoff   = PAYOFF[(opp_move, agent_move)]

        self._total_payoff += agent_payoff
        self._opp_total_payoff += opp_payoff
        if agent_move == 0:
            self._coop_count += 1

        self._agent_last_move   = agent_move
        self._opp_last_move     = opp_move
        self._agent_last_payoff = agent_payoff
        self._opp_last_payoff   = opp_payoff

        terminated = self._move_num >= self.n_rounds

        if agent_move == 0 and opp_move == 0:
            step_reward = 0.5
        elif agent_move == 1 and opp_move == 1:
            step_reward = -0.5
        elif agent_move == 1 and opp_move == 0:
            step_reward = 0.2
        else:
            step_reward = -0.5

        reward = step_reward/10 if not terminated else (self._total_payoff / self._move_num)
        
        
        reward += (self._total_payoff - self._opp_total_payoff)/10

        info = {
            "total_payoff":     self._total_payoff,
            "opp_total_payoff": self._opp_total_payoff,
            "avg_payoff":       self._total_payoff / self._move_num,
            "opp_avg_payoff":   self._opp_total_payoff / self._move_num,
            "coop_rate":        self._coop_count / self._move_num,
        }
        return self._obs(), reward, terminated, False, info

    def _obs(self) -> np.ndarray:
        coop_rate = self._coop_count / self._move_num if self._move_num > 0 else 0.0
        return np.array([
            float(self._agent_last_move),
            float(self._opp_last_move),
            float(self._agent_last_payoff) / 5.0,
            float(self._move_num) / self.n_rounds,
            coop_rate,
        ], dtype=np.float32)