import os, pygame
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from agent_v4 import Agent
from button import Button
from openpyxl import Workbook
import pandas as pd
from scipy.stats import pointbiserialr

class GuiProject:
    def __init__(self, survivor, day, detail, reason, action):
        self.num_survivor = survivor
        self.list_day = day
        self.list_survivor_detail = detail
        self.list_reason_survive = reason
        self.list_survivor_action = action
    
    def build_buttons_day(self, num):
        # สร้างปุ่มวัน
        buttons = []
        outter = (self.list_day[num] // 10) + 1
        # print(f"Outter : {outter}")
        for i in range(outter):
            inner = self.list_day[num] - (10 * (i))
            day = inner
            if day > 10:
                day = 10
            for j in range(day):
                rect = pygame.Rect(j * 90, i * 90 + 80, 90, 90)
                buttons.append(rect)
        return buttons

    def show(self):
        pygame.init()
        pygame.display.set_caption("Project Environment")
        screen = pygame.display.set_mode((1900, 980))
        clock = pygame.time.Clock()

        buttons_day = []
        buttons_survivor = []
        running = True
        day = 0
        no_survivor = 0

        # สร้างปุ่ม survivor
        for i in range(self.num_survivor):
            if i < 50:
                buttons_survivor.append(Button(i * 30, 0, 30, 20, str(i + 1), 15, 5))
            else:
                buttons_survivor.append(Button((i - 50) * 30, 20, 30, 20, str(i + 1), 15, 5))

        # print(len(buttons_survivor))

        font = pygame.font.SysFont('Corbel', 20, bold=True)
        
        # สร้างปุ่มวัน
        for i in range(self.num_survivor):
            buttons_day.append(self.build_buttons_day(i))

        # print(self.num_survivor)

        # สร้างปุ่มแสดงกราฟ
        # show_graph_button = Button(1700, 10, 120, 30, "Show Graph", 20)

        # point_biserial_button = Button(1700, 60, 120, 30, "Pont-Biserial", 20)

        # export_file_button = Button(1700, 110, 120, 30, "Export .xlsx", 20)

        # Game loop
        while running:
            screen.fill('white')
            # save_button.draw(screen)
            for i in range(len(buttons_survivor)):
                if buttons_survivor[i].draw(screen):
                    no_survivor = i
                    day = 0
            
            # # แสดงกราฟ
            # if show_graph_button.draw(screen):
            #     self.plot_graph()

            # if point_biserial_button.draw(screen):
            #     self.do_point_biserial()

            # if export_file_button.draw(screen):
            #     self.export_file()

            # หัวข้อ
            title_text = font.render(f"Day : {day}, Survivor : {no_survivor + 1}", True, ('black'))
            screen.blit(title_text, (0, 50))
            # รายละเอียด Survivor
            hp_text = font.render(f"HP : {self.list_survivor_detail[no_survivor][day - 1][0]}", True, ('black'))
            screen.blit(hp_text, (1000, 100))
            axe_text = font.render(f"Axe : {self.list_survivor_detail[no_survivor][day - 1][1]}", True, ('black'))
            screen.blit(axe_text, (1000, 150))
            wood_text = font.render(f"Wood : {self.list_survivor_detail[no_survivor][day - 1][2]}", True, ('black'))
            screen.blit(wood_text, (1000, 200))
            food_text = font.render(f"Food : {self.list_survivor_detail[no_survivor][day - 1][3]}", True, ('black'))
            screen.blit(food_text, (1000, 250))
            water_text = font.render(f"Water : {self.list_survivor_detail[no_survivor][day - 1][4]}", True, ('black'))
            screen.blit(water_text, (1000, 300))
            herb_text = font.render(f"Herb : {self.list_survivor_detail[no_survivor][day - 1][5]}", True, ('black'))
            screen.blit(herb_text, (1000, 350))
            tree_text = font.render(f"Tree : {self.list_survivor_detail[no_survivor][day - 1][6]}", True, ('black'))
            screen.blit(tree_text, (1000, 400))
            animal_text = font.render(f"Animal for food : {self.list_survivor_detail[no_survivor][day - 1][9]}", True, ('black'))
            screen.blit(animal_text, (1000, 450))
            river_text = font.render(f"River for water : {self.list_survivor_detail[no_survivor][day - 1][7]}", True, ('black'))
            screen.blit(river_text, (1000, 500))
            plant_text = font.render(f"Plant for herb : {self.list_survivor_detail[no_survivor][day - 1][8]}", True, ('black'))
            screen.blit(plant_text, (1000, 550))
            sick_text = font.render(f"Sick : {self.list_survivor_detail[no_survivor][day - 1][10]}", True, ('black'))
            screen.blit(sick_text, (1000, 600))
            shelter_text = font.render(f"Shelter : {self.list_survivor_detail[no_survivor][day - 1][11]}", True, ('black'))
            screen.blit(shelter_text, (1000, 650))
            campfire_text = font.render(f"Campfire : {self.list_survivor_detail[no_survivor][day - 1][12]}", True, ('black'))
            screen.blit(campfire_text, (1000, 700))
            reason_survive_text = font.render(f"Status : {self.list_reason_survive[no_survivor]}", True, ('black'))
            screen.blit(reason_survive_text, (1000, 750))

            # รายละเอียดการกระทำ
            eat_status = ""
            if self.list_survivor_action[no_survivor][day - 1][3] == 0:
                eat_status = "Nothing"
            elif self.list_survivor_action[no_survivor][day - 1][3] == 1:
                eat_status = "1 Meal"
            elif self.list_survivor_action[no_survivor][day - 1][3] == 2:
                eat_status = "2 Meals"
            elif self.list_survivor_action[no_survivor][day - 1][3] == 3:
                eat_status = "3 Meal"
            eat_text = font.render(f"Eat : {eat_status}", True, ('black'))
            screen.blit(eat_text, (1200, 100))

            # สร้างปุ่มวัน                
            a,b = pygame.mouse.get_pos()
            for index, button in enumerate(buttons_day[no_survivor]):
                date = "Day " + str(index + 1)
                day_text = font.render(date, True, ('black'))
                # ปุ่มเปลี่ยนวัน
                if button.x <= a <= button.x + 90 and button.y <= b <= button.y + 90:
                    pygame.draw.rect(screen, ('yellow'), button)
                else:
                    pygame.draw.rect(screen, ('black'), button, 2)
                screen.blit(day_text, (button.x + 10, button.y + 35))  
            
            pygame.display.update()
            clock.tick(60)  # limits FPS to 60

            # ควบคุมปุ่ม
            for event in pygame.event.get():                    
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for index, button in enumerate(buttons_day[no_survivor]):
                        if button.collidepoint(event.pos):
                            day = index + 1
                            # print(f"Button Day {index+1} clicked!")
        # Quit Pygame
        pygame.quit()


# agent = Agent()
# agent.train()
# # agent.train()
# gui = GuiProject(agent.num_survivor,
#                  agent.list_day,
#                  agent.list_survivor_detail,
#                  agent.list_reason_survive,
#                  agent.list_survivor_action,
#                  agent.list_data)
# # gui.plot_graph()
# gui.show()

