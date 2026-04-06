# Import Required Libraries
import numpy as np
import tensorflow as tf
import gymnasium as gym
import gymnasium_env
from collections import deque
import random
import streamlit as st

env = gym.make('gymnasium_env/GridWorld-v0', size=5)

from enum import IntEnum

class StateIndex(IntEnum):
    HP = 0
    AXE = 1
    WOOD = 2
    FOOD = 3
    WATER = 4
    HERB = 5
    TREE = 6
    RIVER = 7
    PLANT = 8
    ANIMAL = 9
    SICK = 10
    SHELTER = 11
    CAMPFIRE = 12
    DAY = 13

class InfoIndex(IntEnum):
    DEAD = 0
    SURVIVED = 1
    HERB_USE = 2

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
        header = ["no", "hp", "act1", "act2", "act3", "act4", "act5", "act6", "act7",
                          "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb", "days", "status"]
        self.list_data.append(header)
        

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
            
            # data = [no_survivor,hp,act1,act2,act3,act4,act5,act6,act7,act8,eat0,eat1,eat2,eat3,wood,food,water,herb,status]
            data = []
            num_action = [0,0,0,0,0,0,0]
            num_eat = [0,0,0,0]
            num_resource_use = [0,0,0,0]

            # data[0]   no
            data.append(episode + 1)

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

                    # with tf.GradientTape() as tape:
                    #     q_values = dqn_agent(states)
                    #     next_q = target_net(next_states)
                    #     max_next_q = tf.reduce_max(next_q, axis=1)
                    #     target_q = q_values.numpy()
                    #     for i in range(batch_size):
                    #         target_q[i, actions[i]] = rewards[i] + discount_factor * max_next_q[i] * (1 - dones[i])
                    #     loss = loss_fn(target_q, q_values)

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
                    

                    # data[1]   hp
                    data.append(int(list_detail[len(list_detail) - 1][0]))

                    # data[2-9]   action
                    for i in range(len(num_action)):
                        data.append(num_action[i])
                        if num_action[i] == 6:
                            num_resource_use[0] += 6
                        elif num_action[i] == 7:
                            num_resource_use[0] += 2

                    # data[10-13]   eat
                    for i in range(len(num_eat)):
                        data.append(num_eat[i])
                        if i == 1:
                            num_resource_use[1] += num_eat[i]
                            num_resource_use[2] += num_eat[i]
                        elif i == 2:
                            num_resource_use[1] += num_eat[i] * 2
                            num_resource_use[2] += num_eat[i] * 2
                        elif i == 3:
                            num_resource_use[1] += num_eat[i] * 3
                            num_resource_use[2] += num_eat[i] * 3

                    num_resource_use[3] += info["herb_use"]
                    # print(info["herb_use"])

                    # data[14-17]   resource
                    for i in range(len(num_resource_use)):
                        data.append(num_resource_use[i])

                    list_detail = []
                    list_action = []

                    # data[18]   survive day
                    data.append(self.list_day[len(self.list_day) - 1])

                    # data[19]   status
                    if step // 4 + 1 == max_steps_per_episode // 4:
                        data.append(1)
                        self.list_reason_survive.append("survived")
                    elif state[StateIndex.HP] <= 0:
                        data.append(0)
                        self.list_reason_survive.append("dead")

                    st.warning(f"Survivor : {episode + 1} ({self.list_reason_survive[len(self.list_reason_survive) - 1]})")

                    # print(f"Survivor : {episode + 1} ({self.list_reason_survive[len(self.list_reason_survive) - 1]})")
                    break

            self.episode_rewards.append(episode_reward)
            # print(f"Episode {episode} | Reward: {episode_reward} | Epsilon: {exploration_prob:.3f}")
            exploration_prob = max(min_exploration_prob, exploration_prob * exploration_decay)

            if episode % 10 == 0 and episode != 0:
                target_net.set_weights(dqn_agent.get_weights())
            
            # if (episode + 1)%10==0:
                # print(f"Episode {episode + 1}: Reward = {episode_reward}")

            self.list_data.append(data)
            data = []
        
        # for i in self.list_survivor_detail:
        #     for j in i:
        #         print(j)
        #     print("\n")