import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env
from collections import deque
import random
import streamlit as st

env = gym.make('gymnasium_env/GridWorld-v0', size=5)

from enum import IntEnum

class DQN(tf.keras.Model):
    def __init__(self, num_actions):
        super(DQN, self).__init__()
        self.dense1 = tf.keras.layers.Dense(24, activation='relu')
        self.dense2 = tf.keras.layers.Dense(24, activation='relu')
        self.output_layer = tf.keras.layers.Dense(num_actions, activation='linear')

    def call(self, inputs):
        x = self.dense1(inputs) 
        x = self.dense2(x)
        return self.output_layer(x)

class Agent:

    def train(self, hp=100,num_survivor=1, max_day=100, tree=100, plant=100, animal=100):
        num_actions = env.action_space.n
        dqn_agent = DQN(num_actions)
        target_net = DQN(num_actions)
        target_net.set_weights(dqn_agent.get_weights())
        memory = deque(maxlen=5000)
        batch_size = 32
        learning_rate = 0.001
        discount_factor = 0.99
        exploration_prob = 1.0
        exploration_decay = 0.995
        min_exploration_prob = 0.05

        loss_fn = tf.keras.losses.MeanSquaredError()
        optimizer = tf.keras.optimizers.Adam(learning_rate)
        
        num_episodes = num_survivor
        self.num_survivor = num_survivor
        max_steps_per_episode = 4 * max_day     # Number Day Survive = 4(action) * n(Day survive)
        self.max_day = 4 * max_day              # Number Day Survive = 4(action) * n(Day survive)
        self.episode_rewards = []

        for episode in range(num_episodes):
            list_detail = []
            list_detail_small = []
            list_action = []
            action_work = []
            state, info = env.reset(options={"hp": hp, "max_day": max_day, 
                                             "tree":tree, "plant": plant, "animal": animal})
            # state, _ = env.reset()
            state = state / 100.0
            episode_reward = 0

            for step in range(max_steps_per_episode):
                mask = env.unwrapped.get_valid_action_mask()

                if np.random.rand() < exploration_prob:
                    action = np.random.choice(np.where(mask == 1)[0])
                    action_work.append(action)
                else:
                    q = dqn_agent(state[np.newaxis]).numpy()[0]
                    action = np.argmax(np.where(mask == 1, q, -1e9))
                    action_work.append(action)

                next_state, reward, terminated, truncated, info = env.step(action)
                next_state = next_state / 100.0
                done = terminated or truncated

                memory.append((state, action, reward, next_state, done))
                state = next_state
                episode_reward += reward

                if len(memory) >= batch_size:
                    batch = random.sample(memory, batch_size)
                    states = np.vstack([b[0] for b in batch])
                    actions = np.array([b[1] for b in batch])
                    rewards = np.array([b[2] for b in batch])
                    next_states = np.vstack([b[3] for b in batch])
                    dones = np.array([b[4] for b in batch])

                    with tf.GradientTape() as tape:
                        q_values = dqn_agent(states)
                        next_q = target_net(next_states)
                        max_next_q = tf.reduce_max(next_q, axis=1)

                        targets = rewards + discount_factor * max_next_q * (1 - dones)
                        
                        action_masks = tf.one_hot(actions, num_actions)
                        q_selected = tf.reduce_sum(q_values * action_masks, axis=1)

                        loss = loss_fn(targets, q_selected)

                    grads = tape.gradient(loss, dqn_agent.trainable_variables)
                    optimizer.apply_gradients(zip(grads, dqn_agent.trainable_variables))

                if done:
                    break

            self.episode_rewards.append(episode_reward)
            exploration_prob = max(min_exploration_prob, exploration_prob * exploration_decay)

            if episode % 10 == 0 and episode != 0:
                target_net.set_weights(dqn_agent.get_weights())