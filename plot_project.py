import matplotlib.pyplot as plt
from pathlib import Path


class PlotProject:
    def __init__(self, survivor, day, detail, reason, action):
        self.num_survivor = survivor
        self.list_day = day
        self.list_survivor_detail = detail
        self.list_reason_survive = reason
        self.list_survivor_action = action

    def draw_graph(self):
        # Save the figure
        savefig_folder = Path("_static/img/tutorials/")
        savefig_folder.mkdir(parents=True, exist_ok=True)
        # Plot 1
        # x = []
        # y = []
        # x = ['Dead','Survived','Helper']
        # y_dead = []
        # y_survived = []
        # y_helper = []
        # for i in range(len(self.list_day)):
        #     if self.list_reason_survive[i] == "dead":
        #         y_dead.append(self.list_day[i])
        #     elif self.list_reason_survive[i] == "survived":
        #         y_survived.append(self.list_day[i])
        #     elif self.list_reason_survive[i] == "helper":
        #         y_helper.append(self.list_day[i])
        # y.append(len(y_dead))
        # y.append(len(y_survived))
        # y.append(len(y_helper))
        # plt.title("Type of Survivors")
        # plt.ylabel("Survive or Dead")
        # plt.xlabel("Number of survivors")
        # plt.barh(x, y)
        # for i in range(len(x)):
        #     plt.text(y[i] // 2 + 0.5, x[i], y[i], ha='center')
        # plt.savefig(
        #     savefig_folder / "1.png",
        #     bbox_inches="tight",
        #     dpi=150,
        # )
        # plt.show()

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
        # x = []
        # y = []
        # for i in range(len(self.list_day)):
        #     x.append(i + 1)
        #     if self.list_reason_survive[i] == "dead":
        #         y.append(1)
        #     elif self.list_reason_survive[i] == "survived":
        #         y.append(2)
        #     elif self.list_reason_survive[i] == "helper":
        #         y.append(3)
        # plt.bar(x,y,width=0.2)
        # plt.xticks(x)   # ให้แกน X แสดงค่าตาม list x
        # for i in range(len(x)):
        #     plt.text(x[i], y[i] // 2, y[i], ha='center')
        # plt.title("Day of Survivors")
        # plt.xlabel("Survive")
        # plt.ylabel("Reason Survive")
        # plt.savefig(
        #     savefig_folder / "2.png",
        #     bbox_inches="tight",
        #     dpi=150,
        # )
        # plt.show()

        # Plot 3
        # for i in range(len(self.list_survivor_detail)):
        #     x = []
        #     y = []
        #     for j in range(len(self.list_survivor_detail[i])):
        #         y.append(self.list_survivor_detail[i][j][0])
        #         x.append(j + 1)
        #     status = ""    
        #     status = self.list_reason_survive[i]
        #     plt.subplot(10, 10, i + 1)
        #     plt.title(f"Status : {status}")
        #     plt.plot(x,y)
        # plt.subplots_adjust(wspace=0.6, hspace=1.2)
        # plt.savefig(
        #     savefig_folder / "3.png",
        #     dpi=150,
        # )
        # plt.show()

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

        x = []
        y = []
        for i in range(len(self.list_day)):
            y.append(self.list_day[i])
            x.append(i + 1)
        plt.bar(x,y)
        plt.show()