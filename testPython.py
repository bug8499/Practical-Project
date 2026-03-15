from enum import Enum
import numpy as np

# resource = {
#         "wood": 0,
#         "food": 0,
#         "supply": 0,
#     }

# print(resource)
# resource["wood"] = 5
# resource["wood"] += 5
# print(resource["wood"])

class Helper(Enum):
    plane = 0
    ship = 1
    rescue_team = 2

help = {
    Helper.plane.value: 10,
    Helper.ship.value: 20,
    Helper.ship.value: 30
}
random_helper = np.random.choice(range(0,len(Helper)))
print(random_helper)
print(np.random.choice(range(0,len(Helper))))

print(help[Helper.plane.value])