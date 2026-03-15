import os, pygame
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from agent_v2 import Agent
from button import Button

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

        # สร้างปุ่มแสดงกราฟ
        show_graph_button = Button(1700, 10, 120, 30, "Show Graph", 20)

        # Game loop
        while running:
            screen.fill('white')
            # save_button.draw(screen)
            for i in range(len(buttons_survivor)):
                if buttons_survivor[i].draw(screen):
                    no_survivor = i
                    day = 0
            
            # แสดงกราฟ
            if show_graph_button.draw(screen):
                self.plot_graph()

            # หัวข้อ
            title_text = font.render(f"Day : {day}, Survivor : {no_survivor + 1}", True, ('black'))
            screen.blit(title_text, (0, 50))
            # รายละเอียด Survivor
            hp_text = font.render(f"HP : {self.list_survivor_detail[no_survivor][day - 1][0]}", True, ('black'))
            screen.blit(hp_text, (1000, 100))
            stamina_text = font.render(f"Stamina : {self.list_survivor_detail[no_survivor][day - 1][1]}", True, ('black'))
            screen.blit(stamina_text, (1000, 150))
            axe_text = font.render(f"Axe : {self.list_survivor_detail[no_survivor][day - 1][2]}", True, ('black'))
            screen.blit(axe_text, (1000, 200))
            flare_text = font.render(f"Flare : {self.list_survivor_detail[no_survivor][day - 1][3]}", True, ('black'))
            screen.blit(flare_text, (1000, 250))
            wood_text = font.render(f"Wood : {self.list_survivor_detail[no_survivor][day - 1][4]}", True, ('black'))
            screen.blit(wood_text, (1000, 300))
            food_text = font.render(f"Food : {self.list_survivor_detail[no_survivor][day - 1][5]}", True, ('black'))
            screen.blit(food_text, (1000, 350))
            water_text = font.render(f"Water : {self.list_survivor_detail[no_survivor][day - 1][6]}", True, ('black'))
            screen.blit(water_text, (1000, 400))
            herb_text = font.render(f"Herb : {self.list_survivor_detail[no_survivor][day - 1][7]}", True, ('black'))
            screen.blit(herb_text, (1000, 450))
            reason_survive_text = font.render(f"Status : {self.list_reason_survive[no_survivor]}", True, ('black'))
            screen.blit(reason_survive_text, (1000, 500))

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

    def plot_graph(self):
        # Save the figure
        savefig_folder = Path("_static/img/tutorials/")
        savefig_folder.mkdir(parents=True, exist_ok=True)
        # Plot 1
        x = []
        y = []
        x = ['Dead','Survived','Helper']
        y_dead = []
        y_survived = []
        y_helper = []
        for i in range(len(self.list_day)):
            if self.list_reason_survive[i] == "dead":
                y_dead.append(self.list_day[i])
            elif self.list_reason_survive[i] == "survived":
                y_survived.append(self.list_day[i])
            elif self.list_reason_survive[i] == "helper":
                y_helper.append(self.list_day[i])
        y.append(len(y_dead))
        y.append(len(y_survived))
        y.append(len(y_helper))
        plt.title("Type of Survivors")
        plt.ylabel("Survive or Dead")
        plt.xlabel("Number of survivors")
        plt.barh(x, y)
        for i in range(len(x)):
            plt.text(y[i] // 2 + 0.5, x[i], y[i], ha='center')
        plt.savefig(
            savefig_folder / "1.png",
            bbox_inches="tight",
            dpi=150,
        )
        plt.show()

        # Plot 2
        # x = []
        # y = []
        # for i in range(len(self.list_day)):
        #     x.append(i + 1)
        #     y.append(self.list_day[i])
        # plt.bar(x,y,width=0.2)
        # plt.xticks(x)   # ให้แกน X แสดงค่าตาม list x
        # for i in range(len(x)):
        #     plt.text(x[i], y[i] // 2, y[i], ha='center')
        # plt.title("Day of Survivors")
        # plt.xlabel("Survive")
        # plt.ylabel("Day")
        # plt.savefig(
        #     savefig_folder / "2.png",
        #     bbox_inches="tight",
        #     dpi=150,
        # )
        # plt.show()
        x = []
        y = []
        for i in range(len(self.list_day)):
            x.append(i + 1)
            if self.list_reason_survive[i] == "dead":
                y.append(1)
            elif self.list_reason_survive[i] == "survived":
                y.append(2)
            elif self.list_reason_survive[i] == "helper":
                y.append(3)
        plt.bar(x,y,width=0.2)
        plt.xticks(x)   # ให้แกน X แสดงค่าตาม list x
        for i in range(len(x)):
            plt.text(x[i], y[i] // 2, y[i], ha='center')
        plt.title("Day of Survivors")
        plt.xlabel("Survive")
        plt.ylabel("Reason Survive")
        plt.savefig(
            savefig_folder / "2.png",
            bbox_inches="tight",
            dpi=150,
        )
        plt.show()

        # Plot 3
        for i in range(len(self.list_survivor_detail)):
            x = []
            y = []
            for j in range(len(self.list_survivor_detail[i])):
                y.append(self.list_survivor_detail[i][j][0])
                x.append(j + 1)
            status = ""    
            status = self.list_reason_survive[i]
            plt.subplot(10, 10, i + 1)
            plt.title(f"Status : {status}")
            plt.plot(x,y)
        plt.subplots_adjust(wspace=0.6, hspace=1.2)
        plt.savefig(
            savefig_folder / "3.png",
            dpi=150,
        )
        plt.show()

        # Plot 4
        for i in range(len(self.list_survivor_detail)):
            x = []
            y1 = [] # Food
            y2 = [] # Water
            for j in range(len(self.list_survivor_detail[i])):
                y1.append(self.list_survivor_detail[i][j][5])
                y2.append(self.list_survivor_detail[i][j][6])
                x.append(j + 1)
            status = ""
            status = self.list_reason_survive[i]
            plt.subplot(10, 10, i + 1)
            plt.title(f"Status : {status}")
            plt.plot(x, y1, color='r', label='Food')
            plt.plot(x, y2, color='g', label='Water')
            # plt.xlabel("Day")
            # plt.ylabel("Food(R), Water(G)")
        # plt.legend()
        plt.subplots_adjust(wspace=0.6, hspace=1.2)
        plt.savefig(
            savefig_folder / "4.png",
            dpi=150,
        )
        plt.show()

agent = Agent()
agent.train()
gui = GuiProject(agent.num_survivor,
                 agent.list_day,
                 agent.list_survivor_detail,
                 agent.list_reason_survive,
                 agent.list_survivor_action)
# gui.plot_graph()
gui.show()

