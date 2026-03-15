import time
import sys, pygame



# run_gymnasium_env.py

# import gymnasium
# import gymnasium_env
# env = gymnasium.make('gymnasium_env/GridWorld-v0')

# env = gymnasium.make('gymnasium_env/GridWorld-v0', size=10)

#######################################################################################################
# import gymnasium
# import gymnasium_env
# from gymnasium.wrappers import FlattenObservation

# env = gymnasium.make('gymnasium_env/GridWorld-v0')
# wrapped_env = FlattenObservation(env)
# print(wrapped_env.reset())     # E.g.  [3 0 3 3], {}

#######################################################################################################
import gymnasium
import gymnasium_env
from gymnasium.wrappers import Autoreset

env = gymnasium.make('gymnasium_env/GridWorld-v0',size=5, render_mode="human")
# env = gymnasium.make('gymnasium_env/GridWorld-v0',size=5, render_mode="rgb_array")

wrapped_env = Autoreset(env)
print(wrapped_env.reset())     # E.g.  [3 0 3 3], {}

# wrapped_env.render()

#######################################################################################################
# import gymnasium
# import gymnasium_env
# from gymnasium_env.wrappers import RelativePosition

# env = gymnasium.make('gymnasium_env/GridWorld-v0',size=5, render_mode="human")
# wrapped_env = RelativePosition(env)
# print(wrapped_env.reset())     # E.g.  [-3  3], {}
#######################################################################################################

# t = 5
# while t >= 0:
#         # Calculate minutes and seconds from remaining time
#         mins, secs = divmod(t, 60)
#         # Format the time string (e.g., 05:02)
#         timer = '{:02d}:{:02d}'.format(mins, secs)
        
#         # Print the timer on the same line, overwriting the previous output
#         print(f"\rCountdown time: {timer}", end="", flush=True)
        
#         # Pause the program for 1 second
#         time.sleep(1)
#         t -= 1
#         wrapped_env.render()
# print("\nTimes up!!!")

running = True
while running:
    wrapped_env.render()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

wrapped_env.close()
    




