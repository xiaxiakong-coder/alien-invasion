import pygame
from pygame.sprite import Sprite
import math

class AlienBullet(Sprite):
    """管理飞船所发射的子弹的类"""
    
    def __init__(self, ai_game, shooter, dir_x, dir_y, angle):
        """在飞船的当前位置创建一个子弹对象"""
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = (230, 0 ,0)
        self.aliens = ai_game.aliens
        
        self.ship = ai_game.ship
        
        #在（0，0）处创建一个表示子弹的矩形，再设置正确的位置
        self.original_surface = pygame.Surface((3, 10), pygame.SRCALPHA)
        pygame.draw.rect(self.original_surface, self.color, (0, 0, 3, 10))
        
        self.rect = self.original_surface.get_rect()
        self.rect.midtop = shooter.rect.midtop
        old_center = self.rect.center
        
        # 旋转画布，负角度匹配飞行方向
        self.image = pygame.transform.rotate(self.original_surface, angle)
        self.rect = self.image.get_rect()
        self.rect.center = old_center
        
        # 存储用浮点数表示的子弹位置
       
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        
        self.dir_x = dir_x
        self.dir_y = dir_y
        
    def update(self):
        speed = self.settings.alien_bullet_speed
        self.x += self.dir_x * speed
        self.y += self.dir_y * speed
        
        self.rect.x = self.x
        self.rect.y = self.y
        
    def draw_bullet(self):
        """在屏幕上绘制子弹"""
        self.screen.blit(self.image, self.rect)