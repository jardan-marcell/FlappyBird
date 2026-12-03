from time import time

import numpy as np


class FlappyAgent:
    def __init__(self, observation_space_size, action_space, n_iterations):
        self.q_table = np.zeros([*observation_space_size, len(action_space)])
        self.env_action_space = action_space
        self.n_iterations = n_iterations

        self.test = False

    def step(self, state):
        action = 0

        if not self.test:  # and ...:
            # action =
            pass
        else:
            # action =
            # action = return_best_step(state)
            pass
        return action

    def epoch_end(self, epoch_reward_sum):
        pass

    def learn(self, old_state, action, new_state, reward):
        learning_rate = 0.05
        discount_factor = 0.9
        old_state_value = self.get_value(old_state, action)
        new_state_value = max(
            self.get_value(new_state, 0), self.get_value(new_state, 1)
        )

        old_state_new_value = old_state_value + learning_rate * (
            reward + discount_factor * new_state_value - old_state_value
        )
        self.set_value(old_state, action, old_state_new_value)

    def train_end(self):
        # ...

        self.q_table = None  # TODO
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
