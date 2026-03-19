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
    eat_nothing = 0
    eat_small = 1
    eat_medium = 2
    eat_big = 3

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
        self.max_day = 100
        self.eat_done = False
        self.active_done = False
        self.activity_count = 0
        self.max_activity_per_day = 3
        self.step_in_day = 0
        self.reward_day = 0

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
            ActionsEat.eat_nothing.value : 0,
            ActionsEat.eat_small.value: 1,
            ActionsEat.eat_medium.value: 2,
            ActionsEat.eat_big.value: 3,
        }
        self._action_to_activity = {
            ActionsActivity.do_nothing.value: 0,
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
        self.tools["flare"] = 0

        # Reset resource
        self.resource["wood"] = 0
        self.resource["food"] = 0
        self.resource["water"] = 0
        self.resource["herb"] = 0

        # Reset environment
        self.environment["tree"] = 100
        self.environment["river"] = 0
        self.environment["fish"] = 0
        self.environment["animal"] = 10

        observation = self._get_obs()
        info = self._get_info()

        if self.render_mode == "human":
            self._render_frame()

        return observation, info

    def step(self, action):
        reward = 0
        terminated = False
        truncated = False
        reward += 0.5
        num_food = self.resource["food"]
        num_water = self.resource["water"]
        
        num_eat = 0
        eat = 0
        stamina_use = 0
        activity = 0

        if action < len(ActionsEat) and self.eat_done == False:
            num_eat = self._action_to_eat[action]
            eat = action
            self.eat_done = True
        if action >= len(ActionsEat) and self.active_done == False:
            stamina_use = self._action_to_activity[action - len(ActionsEat)]
            activity = action - len(ActionsEat)
            self.activity_count += 1

        # if self.activity_count == self.max_activity_per_day:
        #     self.active_done = True


        # ถ้าครบ 1 วัน
        # if self.eat_done and self.activity_count == 3:
        #     # reward += self._end_day_update(eat, activity)
        #     if self.survivor["dead"] == False and self.survivor["survived"] == False:
        #         self.survivor["survive_day"] += 1

        # Activity Management
        if self.active_done == False:
            self.survivor["stamina"] -= stamina_use
            if activity == ActionsActivity.do_nothing.value:
                self.resource["food"] += 0
                self.environment["animal"] += 0
                reward -= 5
            elif activity == ActionsActivity.find_food.value:
                # print("Find Food")
                self.resource["food"] += 2
                self.environment["animal"] -= 1
                reward += 6
            elif activity == ActionsActivity.find_water.value:
                # print("Find Water")
                self.resource["water"] += 2
                reward += 6
            elif activity == ActionsActivity.find_herb.value:
                # print("Find Herb")
                self.resource["herb"] += 2
                reward += 3
            elif activity == ActionsActivity.make_help.value:
                # print("Make Help")
                self.survivor["helpsign"] = True
                reward += 3
            elif activity == ActionsActivity.cut_tree.value:
                # print("Cut Tree")
                self.resource["wood"] += 3
                self.environment["tree"] -= 1
                reward += 3
            elif activity == ActionsActivity.make_shelter.value and self.resource["wood"] >= 6:
                # print("Make Shelter")
                self.survivor["shelter"] = True
                self.resource["wood"] -= 6
                reward += 12
            elif activity == ActionsActivity.make_campfire.value and self.resource["wood"] >= 1:
                self.survivor["campfire"] = True
                self.resource["wood"] -= 1
                reward += 8

        if self.activity_count == self.max_activity_per_day:
            self.active_done = True

        # Eat Management
        if self.eat_done == True:
            if num_food <= 0 and num_water <= 0:
                reward -= 20
                # if eat == ActionsEat.eat_small.value or num_eat > num_food or num_eat > num_water:
            if eat == ActionsEat.eat_nothing.value:
                self.survivor["hp"] -= 10
                self.survivor["stamina"] = 10
                reward -= 15
            elif eat == ActionsEat.eat_small.value:
                # print("*** Eat 1 Meal ***")
                self.resource["food"] -= num_eat
                self.resource["water"] -= num_eat
                self.survivor["stamina"] = 10
                reward += 2
                # elif eat == ActionsEat.eat_medium.value and num_food >= 2:
            elif eat == ActionsEat.eat_medium.value:
                # print("*** Eat 2 Meal ***")
                self.resource["food"] -= num_eat
                self.resource["water"] -= num_eat
                self.survivor["stamina"] = 10
                if self.survivor["hp"] < 100:
                    self.survivor["hp"] += 5
                if self.survivor["hp"] > 100:
                    self.survivor["hp"] = 100
                reward += 4
                # elif eat == ActionsEat.eat_big.value and num_food > 2:
            elif eat == ActionsEat.eat_big.value:
                # print("*** Eat 3 Meal ***")
                self.resource["food"] -= num_eat
                self.resource["water"] -= num_eat
                self.survivor["stamina"] += 10
                if self.survivor["hp"] < 100:
                    self.survivor["hp"] += 10
                if self.survivor["hp"] > 100:
                    self.survivor["hp"] = 100
                reward += 6
            # else:
            #     self.survivor["hp"] -= 10
            #     self.survivor["stamina"] = 10

        # การจัดการผู้ช่วยให้รอด
        # if self.step_in_day % 4 == 3 and self.survivor["survive_day"] > 50:
        #     chance_helper = np.random.randint(1,101)
        #     helper = np.random.choice(list(Helper))
        #     if chance_helper >= 95:
        #         # print(helper)
        #         if helper == Helper.plane and self.survivor["helpsign"] == True:
        #             self.survivor["survived"] = True
        #         elif helper == Helper.ship and self.tools["flare"] > 0:
        #             self.survivor["survived"] = True
        #         elif helper == Helper.rescue_team and self.tools["flare"] > 0:
        #             self.survivor["survived"] = True

        # One Day Pass
        rate_sick = 0
        if self.eat_done == True and self.active_done == True:
            reward += 10
            # Cure Sick Manangement
            if self.resource["herb"] > 2 and self.survivor["sick"] == True:
                chance_cure = np.random.randint(1,101)
                if chance_cure > 70:
                    # print("+++ Cure Sick +++")
                    self.survivor["sick"] = False
            else:
                # Sick Management
                if self.survivor["sick"] == True:
                    # print("+++ Sick +++")
                    self.survivor["hp"] -= 1
                    reward -= 1
                else:
                    if self.survivor["campfire"] == False:
                        rate_sick += 5
                    if self.survivor["shelter"] == False:
                        rate_sick += 10
                    chance_sick = np.random.randint(1,101)
                    if chance_sick >= (100 - chance_sick):
                        self.survivor["sick"] = True
            
            # Reset for next day
            self.eat_done = False
            self.active_done = False
            self.activity_count = 0
            self.survivor["campfire"] = False
            if self.survivor["dead"] == False and self.survivor["survived"] == False:
                self.survivor["survive_day"] += 1
                # print("=== Survived Day", self.survivor["survive_day"],"===")

            # reward = self.reward_day
            # self.reward_day = 0

        # การจัดกการ reward, terminated, truncated

        # reward = 0
        # terminated = False
        # truncated = False

        if self.survivor["survived"] == True or self.survivor["survive_day"] == self.max_day:
            truncated = True
            reward += 100
            # print("*** Survivor Survived By Day ***")

        # if self.survivor["survived"] == True:
        #     terminated = True
        #     reward+= 100
            # print("*** Survivor Survived By Helper ***")

        if self.survivor["hp"] <= 0:
            terminated = True
            reward -= 100
            self.survivor["dead"] = True
            # print("*** Survivor Dead ***")

        # การจัดการ observation
        observation = self._get_obs()

        # การจัดการ info
        info = self._get_info()

        self.step_in_day += 1
        # print(self.step_in_day)
        
        # terminated → จบเพราะภารกิจสำเร็จ/ล้มเหลว
        # truncated → จบเพราะหมดเวลา (time limit)

        # print("HP Step :",self.survivor["hp"])
        # print(f'Resource : Food {self.resource["food"]}, Water {self.resource["water"]}, Wood {self.resource["wood"]}')

        return observation, reward, terminated, truncated, info

    def get_valid_action_mask(self):
        mask = np.zeros(self.action_space.n)
        if self.step_in_day % 4 == 3:
            mask[0:len(ActionsEat)] = 1
            if self.resource["food"] > 0 and self.resource["water"] > 0:
                mask[0] = 0
            if self.resource["food"] < 1 or self.resource["water"] < 1:
                mask[1] = 0
            if self.resource["food"] < 2 or self.resource["water"] < 2:
                mask[2] = 0    
            if self.resource["food"] < 3 or self.resource["water"] < 3:
                mask[3] = 0
        else:
            mask[len(ActionsEat):len(ActionsEat) + len(ActionsActivity)] = 1
            # Shelter Make
            if self.survivor["shelter"] == True or self.resource["wood"] < 6:
                mask[10] = 0
            # Help Sign Make
            if self.survivor["helpsign"] == True:
                mask[8] = 0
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