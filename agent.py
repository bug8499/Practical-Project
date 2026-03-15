# Import Required Libraries
import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env

env = gym.make('gymnasium_env/GridWorld-v0',size=5, render_mode="human")

from enum import IntEnum

class StateIndex(IntEnum):
    HP = 0
    STAMINA = 1
    AXE = 2
    FLARE = 3
    WOOD = 4
    FOOD = 5
    WATER = 6
    HERB = 7
    TREE = 8
    RIVER = 9
    FISH = 10
    ANIMAL = 11

# Define the DQN Model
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

# num_actions = env.action_space.n
num_actions = int(np.prod(env.action_space.nvec))
dqn_agent = DQN(num_actions)

# Define the DQN Algorithm Parameters
learning_rate = 0.001
discount_factor = 0.99
# Initial exploration probability
exploration_prob = 1.0
# Decay rate of exploration probability
exploration_decay = 0.995
# Minimum exploration probability
min_exploration_prob = 0.1

# # Initialize the CartPole Environment
# env = gym.make('CartPole-v1')

# Define the Loss Function and Optimizer
loss_fn = tf.keras.losses.MeanSquaredError()
optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)

# Training the DQN
num_episodes = 100  # Number Survivor
max_steps_per_episode = 100 # Number Day Survive

def preprocess_state(state):
    return np.concatenate([v for v in state.values()])

for episode in range(num_episodes):
    state, info = env.reset()
    episode_reward = 0

    print(f"Survivor : {episode + 1}")

    # print(f"Agent: {state['agent']} | Target: {state['target']}")
    for step in range(max_steps_per_episode):
        # Choose action using epsilon-greedy policy
        if np.random.rand() < exploration_prob:
            action = env.action_space.sample()  # Explore randomly
        else:
            action = np.argmax(dqn_agent(state[np.newaxis, :]))

            # state_array = preprocess_state(state)
            # action = np.argmax(dqn_agent(state_array[np.newaxis, :]))

        print(f"Day : {step + 1}")
        print(f"Action : {action}")
        next_state, reward, terminated, truncated, info = env.step(action)
        done = terminated or truncated
        print(f"Resource : Food {state[StateIndex.FOOD]}, Water {state[StateIndex.WATER]}, Wood {state[StateIndex.WOOD]}")
        # Update the Q-values using Bellman equation
        with tf.GradientTape() as tape:
            # state_array = preprocess_state(state)
            # current_q_values = dqn_agent(state_array[np.newaxis, :])
            # next_state_array = preprocess_state(next_state)
            # next_q_values = dqn_agent(next_state_array[np.newaxis, :])

            current_q_values = dqn_agent(state[np.newaxis, :])
            next_q_values = dqn_agent(next_state[np.newaxis, :])
            max_next_q = tf.reduce_max(next_q_values, axis=-1)
            target_q_values = current_q_values.numpy()
            # target_q_values[0, action] = reward + discount_factor * max_next_q * (1 - done)

            # edit
            target_q_values[0, action] = reward + discount_factor * max_next_q * (1 - done)

            loss = loss_fn(current_q_values, target_q_values)

        gradients = tape.gradient(loss, dqn_agent.trainable_variables)
        optimizer.apply_gradients(zip(gradients, dqn_agent.trainable_variables))

        state = next_state
        episode_reward += reward

        # print(f"Agent: {state['agent']} | Target: {state['target']}")
        if done:
            break

    # Decay exploration probability
    exploration_prob = max(min_exploration_prob, exploration_prob * exploration_decay)

    # if np.array_equal(state['agent'], state['target']):
    #     print(f"Step {step}")
        # print(f"Episode {episode + 1}: Reward = {episode_reward}")

    print(f"Hp : {state[StateIndex.HP]}")  # hp
    print("===========================================================================================")

# print(type(state))