# Import Required Libraries
import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env
from collections import deque
import random

env = gym.make('gymnasium_env/GridWorld-v0', size=5)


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
    def __init__(self):
        self.num_survivor = 0
        self.max_day = 0

    def train(self, num_survivor=1, max_day=100):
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
        optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)

        num_episodes = num_survivor
        self.num_survivor = num_survivor
        max_steps_per_episode = 4 * max_day     # Number Day Survive = 4(action) * n(Day survive)
        self.max_day = 4 * max_day              # Number Day Survive = 4(action) * n(Day survive)

        for episode in range(num_episodes):
            state, info = env.reset()
            state = state / 100.0
            episode_reward = 0
            for step in range(max_steps_per_episode):
                mask = env.unwrapped.get_valid_action_mask()
                if np.random.rand() < exploration_prob:
                    valid_actions = np.where(mask == 1)[0]
                    action = np.random.choice(valid_actions)
                else:
                    q_values = dqn_agent(state[np.newaxis, :]).numpy()[0]
                    masked_q = np.where(mask == 1, q_values, -1e9)
                    action = np.argmax(masked_q)
                next_state, reward, terminated, truncated, info = env.step(action)
                next_state = next_state / 100.0
                done = terminated or truncated
                memory.append((state, action, reward, next_state, done))
                if len(memory) >= batch_size:
                    batch = random.sample(memory, batch_size)
                    states = np.array([b[0] for b in batch])
                    actions = np.array([b[1] for b in batch])
                    rewards = np.array([b[2] for b in batch])
                    next_states = np.array([b[3] for b in batch])
                    dones = np.array([b[4] for b in batch])
                    next_q = target_net(next_states)
                    max_next_q = tf.reduce_max(next_q, axis=1)
                    targets = dqn_agent(states).numpy()
                    for i in range(batch_size):
                        targets[i, actions[i]] = rewards[i] + discount_factor * max_next_q[i] * (1 - dones[i])
                    with tf.GradientTape() as tape:
                        q_values = dqn_agent(states)
                        loss = loss_fn(targets, q_values)
                    grads = tape.gradient(loss, dqn_agent.trainable_variables)
                    optimizer.apply_gradients(zip(grads, dqn_agent.trainable_variables))
                state = next_state
                episode_reward += reward
                if done:
                    break
            exploration_prob = max(min_exploration_prob, exploration_prob * exploration_decay)
            if episode % 10 == 0:
                target_net.set_weights(dqn_agent.get_weights())