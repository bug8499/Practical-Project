from enum import Enum
import gymnasium as gym
from gymnasium import spaces
import os, sys, pygame
import numpy as np

class ActionsActivity(Enum):
    do_nothing = 0
    find_food = 1
    find_water = 2
    find_herb = 3
    make_help = 4
    cut_tree = 5
    make_shelter = 6
    make_campfire = 7

class ActionsEat(Enum):
    eat_small = 0
    eat_medium = 1
    eat_big = 2

class Helper(Enum):
    plane = 0
    ship = 1
    rescue_team = 2

class GridWorldEnv(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 4}

    survivor = {
        "hp": 0,
        "stamina": 0,
        "survive_day": 0,
        "dead": False,
        "survived": False,
        "sick": False,
        "shelter": False,
        "campfire": False,
        "helpsign": False,
    }
    tools = {
        "axe": 1,
        "flare": 0,
    }
    resource = {
        "wood": 0,
        "food": 0,
        "water": 0,
        "herb": 0,
    }
    environment = {
        "tree": 0,
        "river": 1,
        "fish": 0,
        "animal": 0,
    }

    def __init__(self, render_mode=None, size=5):
        self.size = size  # The size of the square grid
        self.window_size = 512  # The size of the PyGame window

        self.eat_done = False
        self.active_done = False
        self.activity_count = 0
        self.max_activity_per_day = 3
        self.step_in_day = 0

        # Observations are dictionaries with the agent's and the target's location.
        # Each location is encoded as an element of {0, ..., `size`}^2,
        # i.e. MultiDiscrete([size, size]).
        
        self.observation_space = spaces.Box(
            low=0,
            high=100,          # ใส่ค่าที่เหมาะสมกับ state ของคุณ
            shape=(12,),       # ต้องตรงกับจำนวน state
            dtype=np.float32
        )

        # We have 4 actions, corresponding to "right", "up", "left", "down", "right"
        # self.action_space = spaces.MultiDiscrete([len(ActionsEat),len(ActionsActivity),len(ActionsActivity),len(ActionsActivity)])

        self.action_space = spaces.Discrete(len(ActionsEat) + len(ActionsActivity))

        """
        The following dictionary maps abstract actions from `self.action_space` to 
        the direction we will walk in if that action is taken.
        i.e. 0 corresponds to "right", 1 to "up" etc.
        """
        self._action_to_eat = {
            ActionsEat.eat_small.value: 1,
            ActionsEat.eat_medium.value: 2,
            ActionsEat.eat_big.value: 3,
        }
        self._action_to_activity = {
            ActionsActivity.do_nothing: 0,
            ActionsActivity.find_food.value: 2,
            ActionsActivity.find_water.value: 2,
            ActionsActivity.find_herb.value: 2,
            ActionsActivity.make_help.value: 3,
            ActionsActivity.cut_tree.value: 3,
            ActionsActivity.make_shelter.value: 6,
            ActionsActivity.make_campfire.value: 2,
        }

        assert render_mode is None or render_mode in self.metadata["render_modes"]
        self.render_mode = render_mode

        """
        If human-rendering is used, `self.window` will be a reference
        to the window that we draw to. `self.clock` will be a clock that is used
        to ensure that the environment is rendered at the correct framerate in
        human-mode. They will remain `None` until human-mode is used for the
        first time.
        """
        self.window = None
        self.clock = None

    def _get_obs(self):
        return np.array([
            self.survivor["hp"],
            self.survivor["stamina"],
            self.tools["axe"],
            self.tools["flare"],
            self.resource["wood"],
            self.resource["food"],
            self.resource["water"],
            self.resource["herb"],
            self.environment["tree"],
            self.environment["river"],
            self.environment["fish"],
            self.environment["animal"],
        ], dtype=np.float32)
    
    def _get_info(self):
        return {
            "survive_day": self.survivor["survive_day"],
            "dead": self.survivor["dead"],
            "survived": self.survivor["survived"],
        }

    def reset(self, seed=None, options=None):
        # We need the following line to seed self.np_random
        super().reset(seed=seed)

        # Reset init
        self.step_in_day = 0

        # Reset survivor
        self.survivor["hp"] = 100
        self.survivor["stamina"] = 10
        self.survivor["survive_day"] = 0
        self.survivor["dead"] = False
        self.survivor["survived"] = False
        self.survivor["sick"] = False
        self.survivor["shelter"] = False
        self.survivor["campfire"] = False
        self.survivor["helpsign"] = False

        # Reset tools
        self.tools["axe"] = 1
        self.tools["flare"] = 1

        # Reset resource
        self.resource["wood"] = 0
        self.resource["food"] = 10
        self.resource["water"] = 10
        self.resource["herb"] = 0

        # Reset environment
        self.environment["tree"] = 0
        self.environment["river"] = 0
        self.environment["fish"] = 0
        self.environment["animal"] = 10

        observation = self._get_obs()
        info = self._get_info()

        if self.render_mode == "human":
            self._render_frame()

        return observation, info

    def step(self, action):
        # num_food = self.resource["food"]
        # num_water = self.resource["water"]

        # First MultiDiscrete
        # eat = self._action_to_eat[action[0]]
        # act1 = action[1]
        # act2 = action[2]
        # act3 = action[3]
        # activity = [act1, act2, act3]
        # # Do Activity
        # index_activity = 0
        # while(index_activity < len(activity)):
        #     # print(activity[index_activity])
        #     self.survivor["stamina"] -= activity[index_activity]
        #     if action[index_activity] == ActionsActivity.find_food and self.environment["animal"] > 0:
        #         self.resource["food"] += 2
        #         self.environment["animal"] -= 1
        #     elif action[index_activity] == ActionsActivity.find_water:
        #         self.resource["water"] += 2
        #     elif action[index_activity] == ActionsActivity.find_herb:
        #         self.resource["herb"] += 2
        #     elif action[index_activity] == ActionsActivity.make_help:
        #         if self.survivor["helpsign"] == True:
        #             self.survivor["stamina"] += activity[index_activity]
        #         else:
        #             self.survivor["helpsign"] = True
        #     elif action[index_activity] == ActionsActivity.cut_tree:
        #         self.resource["wood"] += 3
        #         self.environment["tree"] -= 1
        #     elif action[index_activity] == ActionsActivity.make_shelter:
        #         if self.survivor["shelter"] == True:
        #             self.survivor["stamina"] += activity[index_activity]
        #         else:
        #             self.survivor["shelter"] = True
        #     elif action[index_activity] == ActionsActivity.make_campfire:
        #         self.survivor["campfire"] = True
        #     index_activity += 1

        # Second Discrete
        reward = 0
        eat = 0
        activity = 0
        print(action)
        if action < 3:
            eat = self._action_to_eat[action]
            self.eat_done = True
        else:
            activity = self._action_to_activity[action - 3]
            self.activity_count += 1

        if self.activity_count == self.max_activity_per_day:
            self.active_done = True

        # ถ้าครบ 1 วัน
        if self.eat_done and self.activity_count == 3:
            reward += self._end_day_update(eat, activity)
            if self.survivor["dead"] == False and self.survivor["survived"] == False:
                self.survivor["survive_day"] += 1

        
        # self.survivor["stamina"] -= activity
        # if action == ActionsActivity.find_food and self.environment["animal"] > 0:
        #     self.resource["food"] += 2
        #     self.environment["animal"] -= 1
        # elif action == ActionsActivity.find_water:
        #     self.resource["water"] += 2
        # elif action == ActionsActivity.find_herb:
        #     self.resource["herb"] += 2
        # elif action == ActionsActivity.make_help:
        #     if self.survivor["helpsign"] == True:
        #         self.survivor["stamina"] += activity
        #     else:
        #         self.survivor["helpsign"] = True
        # elif action == ActionsActivity.cut_tree:
        #     self.resource["wood"] += 3
        #     self.environment["tree"] -= 1
        # elif action == ActionsActivity.make_shelter:
        #     if self.survivor["shelter"] == True:
        #         self.survivor["stamina"] += activity
        #     else:
        #         self.survivor["shelter"] = True
        # elif action == ActionsActivity.make_campfire:
        #     self.survivor["campfire"] = True

        # # Food Water management
        # if num_food > 1 and num_water > 1:
        #     self.resource["food"] -= eat
        #     self.resource["water"] -= eat
        #     if eat == ActionsEat.eat_small.value:
        #         self.survivor["stamina"] = 10
        #     elif eat == ActionsEat.eat_medium.value:
        #         self.survivor["stamina"] = 10
        #         if self.survivor["hp"] < 100:
        #             self.survivor["hp"] += 5
        #         if self.survivor["hp"] > 100:
        #             self.survivor["hp"] = 100
        #     elif eat == ActionsEat.eat_big.value:
        #         self.survivor["stamina"] += 10
        #         if self.survivor["hp"] < 100:
        #             self.survivor["hp"] += 10
        #         if self.survivor["hp"] > 100:
        #             self.survivor["hp"] = 100
        # else:
        #     self.survivor["hp"] -= 10
        #     self.survivor["stamina"] = 10

        # การจัดการผู้ช่วยให้รอด
        if self.step_in_day % 4 == 3:
            chance_helper = np.random.randint(1,101)
            helper = np.random.choice(list(Helper))
            if chance_helper >= 95:
                # print("Helper arrive",helper)
                if helper == Helper.plane and self.survivor["helpsign"] == True:
                    self.survivor["survived"] = True
                elif helper == Helper.ship and self.tools["flare"] > 0:
                    self.survivor["survived"] = True
                elif helper == Helper.rescue_team and self.tools["flare"] > 0:
                    self.survivor["survived"] = True

        # # การจัดการนับวัน
        # if self.survivor["dead"] == False and self.survivor["survived"] == False:
        #     self.survivor["survive_day"] += 1

        # การจัดกการ reward
        reward = 0
        if self.survivor["dead"] == False and self.survivor["hp"] > 0:
            reward = 1

        # การจัดการ terminated
        if self.survivor["hp"] <= 0:
            self.survivor["dead"] = True
        if self.survivor["survive_day"] == 100 and self.survivor["dead"] == False:
            self.survivor["survived"] = True
            reward = 100
        terminated = self.survivor["survived"] or self.survivor["dead"]

        # การจัดการ truncated
        truncated = False
        if self.survivor["survive_day"] == 100:
            self.survivor["survived"] = True
            truncated = True
            reward = reward + 100

        # การจัดการ observation
        observation = self._get_obs()

        # การจัดการ info
        info = self._get_info()
        # print(self.step_in_day)
        self.step_in_day += 1
        # terminated → จบเพราะภารกิจสำเร็จ/ล้มเหลว
        # truncated → จบเพราะหมดเวลา (time limit)
        return observation, reward, terminated, truncated, info
    
    def _end_day_update(self, eat, activity):
        num_food = self.resource["food"]
        num_water = self.resource["water"]

        self.survivor["stamina"] -= activity
        if activity == ActionsActivity.find_food and self.environment["animal"] > 0:
            self.resource["food"] += 2
            self.environment["animal"] -= 1
        elif activity == ActionsActivity.find_water:
            self.resource["water"] += 2
        elif activity == ActionsActivity.find_herb:
            self.resource["herb"] += 2
        elif activity == ActionsActivity.make_help:
            if self.survivor["helpsign"] == True:
                self.survivor["stamina"] += activity
            else:
                self.survivor["helpsign"] = True
        elif activity == ActionsActivity.cut_tree:
            self.resource["wood"] += 3
            self.environment["tree"] -= 1
        elif activity == ActionsActivity.make_shelter:
            if self.survivor["shelter"] == True:
                self.survivor["stamina"] += activity
            else:
                self.survivor["shelter"] = True
        elif activity == ActionsActivity.make_campfire:
            self.survivor["campfire"] = True


        # Food Water management
        if num_food > 1 and num_water > 1:
            self.resource["food"] -= eat
            self.resource["water"] -= eat
            if eat == ActionsEat.eat_small.value:
                self.survivor["stamina"] = 10
            elif eat == ActionsEat.eat_medium.value:
                self.survivor["stamina"] = 10
                if self.survivor["hp"] < 100:
                    self.survivor["hp"] += 5
                if self.survivor["hp"] > 100:
                    self.survivor["hp"] = 100
            elif eat == ActionsEat.eat_big.value:
                self.survivor["stamina"] += 10
                if self.survivor["hp"] < 100:
                    self.survivor["hp"] += 10
                if self.survivor["hp"] > 100:
                    self.survivor["hp"] = 100
        else:
            self.survivor["hp"] -= 10
            self.survivor["stamina"] = 10

        return 1

    def get_valid_action_mask(self):
        mask = np.zeros(self.action_space.n)
        if self.step_in_day % 4 == 0:
            mask[0:len(ActionsEat)] = 1
        else:
            mask[len(ActionsEat):len(ActionsEat) + len(ActionsActivity)] = 1
        return mask

    def render(self):
        if self.render_mode == "rgb_array":
            return self._render_frame()

    def _render_frame(self):
        # print("Working on render frame 2")
        if self.window is None and self.render_mode == "human":
            pygame.init()
            pygame.display.init()
            self.window = pygame.display.set_mode((self.window_size, self.window_size))
        if self.clock is None and self.render_mode == "human":
            self.clock = pygame.time.Clock()

        # canvas = pygame.Surface((self.window_size, self.window_size))
        # canvas.fill((255, 255, 255))
        # pix_square_size = (
        #     self.window_size / self.size
        # )  # The size of a single grid square in pixels

        # # First we draw the target
        # pygame.draw.rect(
        #     canvas,
        #     (255, 0, 0),
        #     pygame.Rect(
        #         pix_square_size * self._target_location,
        #         (pix_square_size, pix_square_size),
        #     ),
        # )
        # # Now we draw the agent
        # pygame.draw.circle(
        #     canvas,
        #     (0, 0, 255),
        #     (self._agent_location + 0.5) * pix_square_size,
        #     pix_square_size / 3,
        # )

        # # Finally, add some gridlines
        # for x in range(self.size + 1):
        #     pygame.draw.line(
        #         canvas,
        #         0,
        #         (0, pix_square_size * x),
        #         (self.window_size, pix_square_size * x),
        #         width=3,
        #     )
        #     pygame.draw.line(
        #         canvas,
        #         0,
        #         (pix_square_size * x, 0),
        #         (pix_square_size * x, self.window_size),
        #         width=3,
        #     )

        # if self.render_mode == "human":
        #     # The following line copies our drawings from `canvas` to the visible window
        #     self.window.blit(canvas, canvas.get_rect())
        #     pygame.event.pump()
        #     pygame.display.update()

        #     # We need to ensure that human-rendering occurs at the predefined framerate.
        #     # The following line will automatically add a delay to
        #     # keep the framerate stable.
        #     self.clock.tick(self.metadata["render_fps"])
        # else:  # rgb_array
        #     return np.transpose(
        #         np.array(pygame.surfarray.pixels3d(canvas)), axes=(1, 0, 2)
        #     )

    def close(self):
        if self.window is not None:
            pygame.display.quit()
            pygame.quit()