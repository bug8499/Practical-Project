# Import Required Libraries
import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env
from collections import deque
import random

# env = gym.make('gymnasium_env/GridWorld-v0',size=5, render_mode="human")
env = gym.make('gymnasium_env/GridWorld-v0', size=5)

from enum import IntEnum

class StateIndex(IntEnum):
    HP = 0
    # STAMINA = 1
    AXE = 1
    # FLARE = 2
    WOOD = 2
    FOOD = 3
    WATER = 4
    HERB = 5
    TREE = 6
    RIVER = 7
    # FISH = 8
    ANIMAL = 8
    SICK = 9
    SHELTER = 10
    CAMPFIRE = 11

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
        self.num_survivor = 0
        self.max_day = 0
        self.list_day = []
        self.list_reason_survive = []
        self.list_survivor_detail = []
        self.list_survivor_action = []
        self.list_data = []
        header = ["no", "hp", "act1", "act2", "act3", "act4", "act5", "act6", "act7", "act8",
                          "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb", "status"]
        self.list_data.append(header)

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
        # exploration_decay = 0.98
        exploration_decay = 0.995
        min_exploration_prob = 0.05
        loss_fn = tf.keras.losses.MeanSquaredError()
        optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)

        # Training the DQN
        # num_episodes = self.num_survivor
        # max_steps_per_episode = self.max_day
        num_episodes = num_survivor
        self.num_survivor = num_survivor
        max_steps_per_episode = 4 * max_day     # Number Day Survive = 4(action) * n(Day survive)
        self.max_day = 4 * max_day              # Number Day Survive = 4(action) * n(Day survive)

        for episode in range(num_episodes):
            list_detail = []
            list_detail_small = []
            list_action = []
            action_work = []
            state, info = env.reset()
            state = state / 100.0
            episode_reward = 0

            # data = [no_survivor,hp,act1,act2,act3,act4,act5,act6,act7,act8,eat0,eat1,eat2,eat3,wood,food,water,herb,status]
            data = []
            num_action = [0,0,0,0,0,0,0,0]
            num_eat = [0,0,0,0]
            num_resource_use = [0,0,0,0]

            # data[0]
            data.append(episode + 1)

            for step in range(max_steps_per_episode):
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
                    list_detail_small = (state * 100).astype(int)
                    list_detail.append(list_detail_small)
                    list_action.append(action_work)

                    # print(action_work)

                    for i in range(len(action_work)):
                        if i == len(action_work) - 1:
                            num_eat[action_work[i]] += 1
                        else:
                            num_action[action_work[i] - len(num_eat)] += 1
                    
                    list_detail_small = []
                    action_work = []

                if done:
                    self.list_day.append(step // 4 + 1)
                    self.list_survivor_detail.append(list_detail)
                    self.list_survivor_action.append(list_action)

                    # data[1]
                    data.append(int(list_detail[len(list_detail) - 1][0]))

                    # data[2-9]
                    for i in range(len(num_action)):
                        data.append(num_action[i])
                        if num_action[i] == 6:
                            num_resource_use[0] += 6
                        elif num_action[i] == 7:
                            num_resource_use[0] += 2

                    # data[10-13]
                    for i in range(len(num_eat)):
                        data.append(num_eat[i])
                        if num_eat[i] == 1:
                            num_resource_use[1] += 1
                            num_resource_use[2] += 1
                        elif num_eat[i] == 2:
                            num_resource_use[1] += 2
                            num_resource_use[2] += 2
                        elif num_eat[i] == 3:
                            num_resource_use[1] += 3
                            num_resource_use[2] += 3
                    # num_resource_use[3] += env.herb_use


                    # data[14-17]
                    for i in range(len(num_resource_use)):
                        data.append(num_resource_use[i])


                    list_detail = []
                    list_action = []

                    # data[18]
                    if step // 4 + 1 == max_steps_per_episode // 4:
                        data.append(1)
                        self.list_reason_survive.append("survived")
                    elif state[StateIndex.HP] <= 0:
                        data.append(0)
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

            self.list_data.append(data)
            data = []
        # print(self.list_day)
        # print(self.list_reason_survive)
        # for i in range(len(self.list_survivor_detail)):
        #     print("List :",i)
        #     for j in range(len(self.list_survivor_detail[i])):
        #         print(self.list_survivor_detail[i][j])
        #     print("++++++++++++++++++++++++++++++++++++++++")

# obj = Agent()
# obj.train()