import pygame

class Shield:
    """管理盾牌的类"""
    def __init__(self, ai_game):
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.settings = ai_game.settings 
        self.color = (0, 0, 230)
        
        self.rect = pygame.Rect(0, 0, 100, 3)
        
    def update(self):
        ship_mid_x, ship_mid_y = self.ai_game.ship.rect.midtop
        self.rect.midbottom = (ship_mid_x, ship_mid_y - 10)
        
    def draw_shield(self):
        pygame.draw.rect(self.screen, self.color, self.rect)