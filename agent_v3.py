# Import Required Libraries
import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env
from collections import deque
import random

# env = gym.make('gymnasium_env/GridWorld-v0',size=5, render_mode="human")
env = gym.make('gymnasium_env/GridWorld-v0',size=5)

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

class Agent:
    def __init__(self):
        self.num_survivor = 4
        self.max_day = 400       # Number Day Survive = 4(action) * n(Day survive)
        self.list_day = []
        self.list_reason_survive = []
        self.list_survivor_detail = []
        self.list_survivor_action = []

    def train(self):
        num_actions = env.action_space.n

        dqn_agent = DQN(num_actions)
        target_net = DQN(num_actions)
        target_net.set_weights(dqn_agent.get_weights())

        memory = deque(maxlen=5000)
        batch_size = 32

        # Define the DQN Algorithm Parameters
        learning_rate = 0.001
        discount_factor = 0.99
        # Initial exploration probability
        exploration_prob = 1.0
        # Decay rate of exploration probability
        # exploration_decay = 0.98
        exploration_decay = 0.995
        # Minimum exploration probability
        min_exploration_prob = 0.05

        # Define the Loss Function and Optimizer
        loss_fn = tf.keras.losses.MeanSquaredError()
        optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)

        # Training the DQN
        num_episodes = self.num_survivor
        max_steps_per_episode = self.max_day

        for episode in range(num_episodes):
            list_detail = []
            list_detail_small = []
            list_action = []
            action_work = []
            state, info = env.reset()
            state = state / 100.0
            episode_reward = 0
            # print(f"Survivor : {episode + 1}")
            for step in range(max_steps_per_episode):
                # if step % 4 == 0:
                #     print("")
                #     print(f"Day : {step // 4 + 1}")

                # Choose action using epsilon-greedy policy
                mask = env.unwrapped.get_valid_action_mask()
                if np.random.rand() < exploration_prob:
                    valid_actions = np.where(mask == 1)[0]
                    action = np.random.choice(valid_actions)
                    action_work.append(action)
                else:
                    q_values = dqn_agent(state[np.newaxis, :]).numpy()[0]
                    masked_q = np.where(mask == 1, q_values, -1e9)
                    action = np.argmax(masked_q)
                    action_work.append(action)

                # print(f"Action : {action}")
                next_state, reward, terminated, truncated, info = env.step(action)
                next_state = next_state / 100.0
                done = terminated or truncated
                memory.append((state, action, reward, next_state, done))

                # Update the Q-values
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

                if len(action_work) == 4:
                    # for i in range(len(state)):
                        # list_detail_small.append(state[i])
                    list_detail_small = (state * 100).astype(int)
                    # print(f"Action {action_work}")
                    # print(f"Survivor : Hp {state[StateIndex.HP]}, Stamina {state[StateIndex.STAMINA]}")
                    # print(f"Resource : Food {state[StateIndex.FOOD]}, Water {state[StateIndex.WATER]}, Wood {state[StateIndex.WOOD]}, Herb {state[StateIndex.HERB]}")
                    list_detail.append(list_detail_small.copy())
                    list_action.append(action_work.copy())
                    list_detail_small = []
                    action_work = []
                if done:
                    self.list_day.append(step // 4 + 1)
                    # for i in range(len(state)):
                    #     self.list_detail.append(state[i])
                    self.list_survivor_detail.append(list_detail)
                    self.list_survivor_action.append(list_action)
                    list_detail = []
                    list_action = []
                    if step // 4 + 1 == max_steps_per_episode // 4:
                        self.list_reason_survive.append("survived")
                    if (step // 4 + 1 < max_steps_per_episode // 4 and state[StateIndex.HP] > 0):
                        self.list_reason_survive.append("helper")
                    elif state[StateIndex.HP] <= 0:
                        self.list_reason_survive.append("dead")
                    print(f"Survivor : {episode + 1} ({self.list_reason_survive[len(self.list_reason_survive) - 1]})")
                    break

            # Decay exploration probability
            exploration_prob = max(min_exploration_prob, exploration_prob * exploration_decay)
            if episode % 10 == 0:
                target_net.set_weights(dqn_agent.get_weights())
            # print(f"Hp : {state[StateIndex.HP]}")  # hp
            # print(f"Total Day : {list_day[episode]}")
            # print("===========================================================================================")

        # print(self.list_day)
        # print(self.list_reason_survive)
        # for i in range(len(self.list_survivor_detail)):
        #     print("List :",i)
        #     for j in range(len(self.list_survivor_detail[i])):
        #         print(self.list_survivor_detail[i][j])
        #     print("++++++++++++++++++++++++++++++++++++++++")

# obj = Agent()
# obj.train()