import sys
from time import sleep
from pathlib import Path
import json
import math
import random
import pygame

from settings import Settings
from game_stats import GameStats
from ship import Ship
from bullet import Bullet
from alien import Alien
from button import Button
from scoreboard import Scoreboard
from alien_bullet import AlienBullet
from shield import Shield

class AlienInvasion:
    """管理游戏资源和行为的类"""
    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        pygame.mixer.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.settings.screen_width = self.screen.get_rect().width
        self.settings.screen_height = self.screen.get_rect().height
        pygame.display.set_caption("Alien Invasion")
        
        # 创建一个用于存储游戏统计信息的实例
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)
        
        
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.alien_bullets = pygame.sprite.Group()
        self.shield = Shield(self)
        
        self._create_fleet()
        
        # 设置背景色
        self.bg_color = (230, 230, 230)
        
        # 游戏启动后处于活跃状态
        self.game_active = False
        
        self._set_play_button()
        
        # 加载音效
        self.shooting_sound = pygame.mixer.Sound("sound_effects/shooting.mp3")
        self.shooting_sound.set_volume(0.2)
        
        self.boom_sound = pygame.mixer.Sound("sound_effects/boom.mp3")
        self.boom_sound.set_volume(0.4)
        
        self.bounce_sound = pygame.mixer.Sound("sound_effects/bounce.mp3")
        self.bounce_sound.set_volume(0.2)
        
        
        
        
    def _set_play_button(self):
        # 创建Play按钮
        self.play_button = Button(self, "Level 1")
        self.play_button.set_center((self.settings.screen_width / 2, 
                                        self.settings.screen_height / 2 - 60))
        
        # 创建难度等级button
        
        self.level_2_button = Button(self, "Level 2")

        self.level_3_button = Button(self, "Level 3")
        self.level_3_button.set_center((self.settings.screen_width / 2, 
                                        self.settings.screen_height / 2 + 60))
    
    
            
        
    def _check_events(self):
        """响应按键和鼠标事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._write_high_score()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
                
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
                
    def _check_play_button(self, mouse_pos):
        """在玩家单击Play按钮时开始新游戏"""
        click_level = 0
        if self.play_button.rect.collidepoint(mouse_pos):
            click_level = 1
        elif self.level_2_button.rect.collidepoint(mouse_pos):
            click_level = 2
        elif self.level_3_button.rect.collidepoint(mouse_pos):
            click_level = 3
            
        if click_level > 0 and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self.stats.reset_stats()
            for _ in range(click_level - 1):
                
                
                self.settings.increase_speed()
                self.stats.increase_level()
                self.sb.prep_image()
                self.sb.show_score()
            
            self.game_active = True
            
            # 清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()
            
            # 创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()
            
            # 隐藏光标
            pygame.mouse.set_visible(False)    
               
            
            
    
    def _start_game(self):
        # 重置游戏的统计信息
            self.stats.reset_stats()
            self.game_active = True
            
            # 清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()
            
            # 创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()
            
            # 隐藏光标
            pygame.mouse.set_visible(False)                   
                    
    def _check_keydown_events(self, event):
        """响应按下"""
        if event.key == pygame.K_RIGHT:
            # 向右移动飞船
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            # 向左移动飞船
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            self._write_high_score()
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_p:
            self._start_game()
    
    def _write_high_score(self):
        high_score_record = self.stats.high_score 
        contents = json.dumps(high_score_record)
        self.stats.path.write_text(contents)  
            
    def _check_keyup_events(self, event):
        """响应释放"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False 
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False       
    
    def _check_alien_bottom(self):
        """检查是否有外星人到达了屏幕的下边缘"""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                # 像飞船被撞倒一样进行处理
                self._ship_hit() 
                break       
    
    def _ship_hit(self):
        """响应飞船和外星人的碰撞"""
        if self.stats.ships_left > 0:
            # 将ship_left减1
            self.stats.ships_left -= 1
            self.boom_sound.play()
            self.sb.prep_ships()
            
            # 清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()
            self.alien_bullets.empty()
            
            # 创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()
            
            # 暂停
            sleep(0.5)
        else:
            self.game_active = False
            
            pygame.mouse.set_visible(True)
            
    def _check_bullet_collisions(self):            
        # 检查是否有子弹击中了外星人
        # 如果是，就删除相应的子弹和外星人
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, True)
        
        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()
        
        if not self.aliens:
            # 删除现有的子弹并创建一个新的外星舰队
            self._start_new_level()
    
    def _check_alien_bullet_hit(self):
        """响应外星人子弹击中飞船"""
        if pygame.sprite.spritecollideany(self.ship, self.alien_bullets):
            self._ship_hit()
            
    def _check_shield_collisions(self):
        """响应子弹撞倒盾牌"""
        hit_bullet = pygame.sprite.spritecollideany(self.shield, 
                                                    self.alien_bullets)
        if hit_bullet:
            self.alien_bullets.remove(hit_bullet)
            self.bounce_sound.play()
            
                  
    
    def _alien_fire(self):
        
        
        all_bottom_y = [alien.rect.bottom for alien in self.aliens.sprites()]
        max_bottom = max(all_bottom_y)
        bottom_row = [alien for alien in self.aliens 
                      if alien.rect.bottom == max_bottom]
        
        shooting_alien = random.choice(bottom_row)
            
        dx = self.ship.rect.centerx - shooting_alien.rect.centerx
        dy = self.ship.rect.centery - shooting_alien.rect.centery
        distance = math.hypot(dx, dy)
        if distance == 0:
            pass
            
        else:
            dir_x = dx / distance
            dir_y = dy / distance
            rad = math.atan2(dir_x, dir_y)
            angle = math.degrees(rad)
            
        if len(self.alien_bullets) < self.settings.alien_bullet_limit:
            alien_bullet = AlienBullet(self, shooting_alien, dir_x, dir_y, angle)
            
            self.alien_bullets.add(alien_bullet)
            
    
    
    def _fire_bullet(self):
        """创建一颗子弹，并将其加入编组bullets"""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self) 
            self.bullets.add(new_bullet)
            self.shooting_sound.play()                      
                    
    def _update_bullets(self):
        """更新子弹的位置并删除已消失的子弹"""
        # 更新子弹的位置
        self.bullets.update()
        
        # 删除已消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        
        self._check_bullet_collisions()
        
    def _update_alien_bullets(self):
        self.alien_bullets.update()
        for alien_bullet in self.alien_bullets.copy():
            if alien_bullet.rect.top >= self.settings.screen_height:
                self.alien_bullets.remove(alien_bullet)

   
            
    def _start_new_level(self):
        # 删除现有的子弹并创建一个新的外星舰队
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()
            
            # 提高等级
            self.stats.increase_level()
            self.sb.prep_level()
                
    def _update_aliens(self):
        """更新外星人舰队中所有外星人的位置"""
        self._check_fleet_edges()
        self.aliens.update()
        
        # 检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
            
        # 检查是否有外星人到达了屏幕的下边缘
        self._check_alien_bottom()
                
    def _create_fleet(self):
        """创建一个外星人舰队"""
        # 创建一个外星人，再不断添加，知道没有空间添加外星人为止
        # 外星人的间距为外星人的宽度和外星人的高度
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        
        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width
            
            # 添加一行外星人后，重置x值并递增y值
            current_x = alien_width
            current_y += 2 * alien_height
            
    def _create_alien(self, x_position, y_position):
        """创建一个外星人并将其加入外星舰队"""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)
        
    def _check_fleet_edges(self):
        """在有外星人到达边缘时采取相应的措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break
        
    def _change_fleet_direction(self):
        """将整个外星舰队向下移动，并改变它们的方向"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1
        
    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()
            
            if self.game_active:
                self.ship.update()
                self.shield.update()
                self._update_bullets()
                self._update_aliens()
                self._alien_fire()
                self._update_alien_bullets()
                self._check_alien_bullet_hit()
                self._check_shield_collisions()
            
            self._update_screen()
            self.clock.tick(60)
    
    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        for alien_bullet in self.alien_bullets.sprites():
            alien_bullet.draw_bullet()
        self.ship.blitme()
        self.shield.draw_shield()
        self.aliens.draw(self.screen)
        
        # 显示得分
        self.sb.prep_image()
        self.sb.show_score()
        
        # 如果游戏处于非活动状态，就绘制Play按钮
        if not self.game_active:
            self.play_button.draw_button()
            self.level_2_button.draw_button()
            self.level_3_button.draw_button()
                    
        pygame.display.flip()
                        
if __name__ == '__main__':
    # 创建游戏实例并运行游戏
    ai = AlienInvasion()
    ai.run_game()