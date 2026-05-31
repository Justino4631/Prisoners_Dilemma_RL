from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback

from env import PrisonersDilemmaEnv
from strategies.tit_for_tat import tit_for_tat
from strategies.suspicious_tit_for_tat import suspicious_tit_for_tat
from strategies.generous_tit_for_tat import generous_tit_for_tat
from strategies.friedman import friedman
from strategies.joss import joss
from strategies.pavlov import pavlov
from strategies.always_cooperate import always_cooperate
from strategies.always_defect import always_defect
from strategies.random_strategy import random_strategy
from strategies.simple_zd_extortionate import simple_zd_extortionate
import random

STRATEGIES = [
    tit_for_tat,
    suspicious_tit_for_tat,
    generous_tit_for_tat,
    friedman,
    joss,
    pavlov,
    random_strategy,
    simple_zd_extortionate
]
random.shuffle(STRATEGIES)

N_ROUNDS    = 200
N_EPISODES  = 5
STEPS_PER_STRATEGY = N_ROUNDS * N_EPISODES
ROUNDS = 200
LOG_EVERY  = 1


#NOTE: AI Generated Class to log running avgs of reward to see model performance over time
class RewardLoggerCallback(BaseCallback):

    def __init__(self, strategy_name: str, log_every: int = LOG_EVERY):
        super().__init__()
        self.strategy_name = strategy_name
        self.log_every = log_every
        self.episode_count = 0
        self.agent_rewards = []
        self.opp_rewards = []

    def _on_step(self) -> bool:
        if self.locals["dones"][0]:
            info = self.locals["infos"][0]
            self.episode_count += 1
            self.agent_rewards.append(info["avg_payoff"])
            self.opp_rewards.append(info["opp_avg_payoff"])

            if self.episode_count % self.log_every == 0:
                n = min(self.log_every, len(self.agent_rewards))
                agent_avg = sum(self.agent_rewards[-n:]) / n
                opp_avg   = sum(self.opp_rewards[-n:]) / n
                advantage = agent_avg - opp_avg
                coop_rate = info["coop_rate"]

                print(
                    f"    episode {self.episode_count:>4}/{N_EPISODES} | "
                    f"agent {info['total_payoff']:.0f} cum / {agent_avg:.2f} pts/round  vs  "
                    f"opp {info['opp_total_payoff']:.0f} cum / {opp_avg:.2f} pts/round  |  "
                    f"advantage {advantage:+.2f}  |  "
                    f"coop rate {coop_rate:.0%}"
                )
        return True
    
env = PrisonersDilemmaEnv(strategy=STRATEGIES[0], n_rounds=N_ROUNDS)
model = PPO("MlpPolicy", env, verbose=0, n_steps=N_ROUNDS)

for round_num in range(ROUNDS):
    print(f"\n{'='*60}")
    print(f"  TRAINING ROUND {round_num + 1} of {ROUNDS}")
    print(f"{'='*60}")
    for strategy in STRATEGIES:
        print(f"\n  >> vs {strategy.__name__} ({N_EPISODES} episodes of {N_ROUNDS} rounds)")
        env.strategy = strategy
        model.set_env(env)
        model.learn(
            total_timesteps=STEPS_PER_STRATEGY,
            callback=RewardLoggerCallback(strategy.__name__),
            reset_num_timesteps=False,
        )

model.save("prisoners_dilemma_model")
print(f"\n{'='*60}")
print("  Training complete — saved prisoners_dilemma_model.zip")
print(f"{'='*60}")