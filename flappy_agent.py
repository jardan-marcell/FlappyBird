from time import time

import numpy as np


class FlappyAgent:
    def __init__(self, observation_space_size, action_space, n_iterations):
        self.q_table = np.zeros([*observation_space_size, len(action_space)])
        self.env_action_space = action_space
        self.n_iterations = n_iterations

        #own
        self.epsilon = 0.0
        self.learning_rate = 0.05
        self.discount_factor = 0.95

        self.test = False

    def step(self, state):
        action = 0
        rng = np.random.default_rng()
        
        if not self.test:  # and ...:
            if probably(self.epsilon):
                action = self.return_best_step(state)
            else:
                return rng.integers(low=0, high=2, size=1)[0]
                epsilon+=0.02
        else:
            action = self.return_best_step(state)
            pass
        return action

    def epoch_end(self, epoch_reward_sum):
        pass

    def learn(self, old_state, action, new_state, reward):

        old_state_value = self.get_value(old_state, action)
        new_state_value = max(
            self.get_value(new_state, 0), self.get_value(new_state, 1)
        )

        old_state_new_value = old_state_value + self.learning_rate * (
            reward + self.discount_factor * new_state_value - old_state_value
        )
        self.set_value(old_state, action, old_state_new_value)

    def train_end(self):
        # ...

        #self.q_table = None  # TODO
        self.test = True

    def get_value(self, state, action):
        return self.q_table[state[0]][state[1]][state[2]][state[3]][action]

    def set_value(self, state, action, value):
        self.q_table[state[0]][state[1]][state[2]][state[3]][action] = value

    def return_best_step(self, state):
        step = 0
        max = self.get_value(state, 0)
        if self.get_value(state, 1) > max:
            step = 1
        return step

def probably(prob: float) -> bool:
    rng = np.random.default_rng()
    return prob < rng.random()