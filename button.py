import pygame

#button class
class Button():
    def __init__(self, x, y, w, h, text, size, x_font = 0, y_font = 0):
        self.x_font = x_font
        self.y_font = y_font
        self.rect = pygame.Rect(x, y, w, h)
        self.clicked = False
        
        font = pygame.font.SysFont('Corbel', size, bold=True)
        self.text = font.render(text, True, ('black'))

    def draw(self, surface):
        action = False
        pos = pygame.mouse.get_pos()

        if self.rect.collidepoint(pos):
            pygame.draw.rect(surface, ('yellow'), self.rect)
            if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
                self.clicked = True
                action = True

        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        
        surface.blit(self.text, (self.rect.x + self.x_font, self.rect.y + self.y_font))

        return action
