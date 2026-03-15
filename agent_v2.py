# Import Required Libraries
import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env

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
        self.num_survivor = 100
        self.max_day = 400       # Number Day Survive = 4(action) * n(Day survive)
        self.list_day = []
        self.list_reason_survive = []
        self.list_survivor_detail = []
        self.list_survivor_action = []

    def train(self):
        num_actions = env.action_space.n
        # num_actions = int(np.prod(env.action_space.nvec))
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
                done = terminated or truncated

                # Update the Q-values using Bellman equation
                with tf.GradientTape() as tape:
                    current_q_values = dqn_agent(state[np.newaxis, :])
                    next_q_values = dqn_agent(next_state[np.newaxis, :])
                    max_next_q = tf.reduce_max(next_q_values, axis=-1)
                    target_q_values = current_q_values.numpy()

                    target_q_values[0, action] = reward + discount_factor * max_next_q * (1 - done)

                    loss = loss_fn(current_q_values, target_q_values)

                gradients = tape.gradient(loss, dqn_agent.trainable_variables)
                optimizer.apply_gradients(zip(gradients, dqn_agent.trainable_variables))

                state = next_state
                episode_reward += reward

                if len(action_work) == 4:
                    for i in range(len(state)):
                        list_detail_small.append(state[i])
                #     print(f"Action {action_work}")
                #     print(f"Survivor : Hp {state[StateIndex.HP]}, Stamina {state[StateIndex.STAMINA]}")
                #     print(f"Resource : Food {state[StateIndex.FOOD]}, Water {state[StateIndex.WATER]}, Wood {state[StateIndex.WOOD]}, Herb {state[StateIndex.HERB]}")
                    list_detail.append(list_detail_small)
                    list_action.append(action_work)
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