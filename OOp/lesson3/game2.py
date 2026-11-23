import datetime
import os
import random
import sys
import pygame


class Player(pygame.sprite.Sprite):

  def __init__(self, x, y, all_sprites, bullets, shoot_sound):
    super().__init__()
    self.image = pygame.Surface((50, 50))
    self.image.fill((97, 175, 239))
    self.rect = self.image.get_rect()
    self.rect.center = (x, y)
    self.speed = 5

    self.all_sprites = all_sprites
    self.bullets = bullets
    self.shoot_sound = shoot_sound

    self.shoot_delay = 250
    self.last_shot = pygame.time.get_ticks()

  def update(self, screen_width, screen_height):
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
      self.rect.x -= self.speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
      self.rect.x += self.speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
      self.rect.y -= self.speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
      self.rect.y += self.speed
    if keys[pygame.K_SPACE]:
      self.shoot()

    if self.rect.left < 0:
      self.rect.left = 0
    if self.rect.right > screen_width:
      self.rect.right = screen_width
    if self.rect.top < 0:
      self.rect.top = 0
    if self.rect.bottom > screen_height:
      self.rect.bottom = screen_height

  def shoot(self):
    now = pygame.time.get_ticks()
    if now - self.last_shot > self.shoot_delay:
      self.last_shot = now
      bullet = Bullet(self.rect.centerx, self.rect.top)
      self.all_sprites.add(bullet)
      self.bullets.add(bullet)

      if self.shoot_sound:
        self.shoot_sound.play()


class Enemy(pygame.sprite.Sprite):

  def __init__(self, screen_width):
    super().__init__()
    self.image = pygame.Surface((40, 40))
    self.image.fill((224, 100, 117))
    self.rect = self.image.get_rect()
    self.rect.x = random.randint(0, screen_width - self.rect.width)
    self.rect.y = random.randint(-100, -40)
    self.speed = random.randint(2, 6)

  def update(self, screen_width, screen_height):
    self.rect.y += self.speed
    if self.rect.top > screen_height:
      self.rect.x = random.randint(0, screen_width - self.rect.width)
      self.rect.y = random.randint(-100, -40)
      self.speed = random.randint(2, 6)


class Bullet(pygame.sprite.Sprite):

  def __init__(self, x, y):
    super().__init__()
    self.image = pygame.Surface((6, 15))
    self.image.fill((229, 192, 123))
    self.rect = self.image.get_rect()
    self.rect.centerx = x
    self.rect.bottom = y
    self.speed = -10

  def update(self, screen_width, screen_height):
    self.rect.y += self.speed
    if self.rect.bottom < 0:
      self.kill()


class Game:

  def __init__(self, game_duration):
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    self.screen_width = 800
    self.screen_height = 600
    self.screen = pygame.display.set_mode(
        (self.screen_width, self.screen_height)
    )
    pygame.display.set_caption("PYGAME GAME")

    self.clock = pygame.time.Clock()
    self.fps = 60
    self.is_running = True
    self.game_over = False

    self.is_menu = True
    self.input_text = ''
    self.game_over_reason = 'Время вышло'
    self.lives = 3
    self.kills_count = 0

    self.score = 0
    self.game_duration = game_duration
    self.start_ticks = pygame.time.get_ticks()
    self.time_left = game_duration

    self.font = pygame.font.SysFont("arial", 40, bold=True)
    self.big_font = pygame.font.SysFont("arial", 40, bold=True)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    sound_path = os.path.join(base_dir, "piu.mp3")
    try:
      self.shoot_sound = pygame.mixer.Sound(sound_path)
      self.shoot_sound.set_volume(0.5)
    except Exception as e:
      print("Звук выстрела не загружен:", e)
      self.shoot_sound = None

    bg_music_path = os.path.join(base_dir, "backsound.mp3")
    try:
      pygame.mixer.music.load(bg_music_path)
      pygame.mixer.music.set_volume(0.3)
      pygame.mixer.music.play(-1)
    except Exception as e:
      print("Фоновая музыка не загружена:", e)

    self.all_sprites = pygame.sprite.Group()
    self.enemies = pygame.sprite.Group()
    self.bullets = pygame.sprite.Group()

    self.player = Player(
        self.screen_width // 2,
        self.screen_height // 2,
        self.all_sprites,
        self.bullets,
        self.shoot_sound,
    )
    self.all_sprites.add(self.player)

    for _ in range(8):
      enemy = Enemy(self.screen_width)
      self.all_sprites.add(enemy)
      self.enemies.add(enemy)

  def run(self):
    while self.is_running:
      self._check_events()
      if not self.is_menu and not self.game_over:
        self._update()
      self._draw()
      self.clock.tick(self.fps)

    pygame.quit()
    sys.exit()

  def _check_events(self):
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        self.is_running = False
      elif event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
          self.is_running = False
          continue

        # ❗ ИСПРАВЛЕНИЕ №1 (главная причина ошибки):
        # Блок меню нужно вложить ВНУТРЬ elif event.type == pygame.KEYDOWN,
        # а не оставлять отдельным if self.is_menu.
        # Сейчас он ниже написан как отдельный `if self.is_menu:` — из-за этого
        # для любого события (MOUSEMOTION, MOUSEBUTTONDOWN, WINDOWEVENT и т.д.)
        # выполняется event.key, а у этих событий атрибута key нет →
        # AttributeError: 'pygame.event.Event' object has no attribute 'key'.
        #
        # Кроме того, event.unicode есть ТОЛЬКО у KEYDOWN, поэтому строку
        # elif event.unicode.isdigit() тоже надо перенести сюда, иначе будет
        # такая же ошибка уже на event.unicode.
        #
        # ❗ ИСПРАВЛЕНИЕ №2 (по логике): при нажатии Enter нужно убедиться,
        # что введённое число > 0 — сейчас если input_text = '' или '0',
        # условие в тернарнике даёт False и подставляется 30, это ок.
        # Но если пользователь ввёл '0', int('0') > 0 = False → 30, тоже ок.
        # Так что логически всё верно, просто следите, что код теперь
        # внутри KEYDOWN.
        if self.is_menu:
          if event.key == pygame.K_RETURN:
            self.game_duration = (
                int(self.input_text)
                if self.input_text.isdigit() and int(self.input_text) > 0
                else 30
            )
            self.time_left = self.game_duration
            self.start_ticks = pygame.time.get_ticks()
            self.is_menu = False
          elif event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
          elif event.unicode.isdigit():
            self.input_text += event.unicode

      # ❌ УДАЛИТЬ/ПЕРЕНЕСТИ ВЫШЕ: вот этот блок сейчас отдельный `if self.is_menu:`
      # Он и является источником AttributeError.
      #
      # if self.is_menu:
      #   if event.key == pygame.K_RETURN:
      #     ...
      #   elif event.key == pygame.K_BACKSPACE:
      #     ...
      #   elif event.unicode.isdigit():
      #     ...

  def _update(self):
    seconds_passed = (pygame.time.get_ticks() - self.start_ticks) / 1000
    self.time_left = max(0.0, self.game_duration - seconds_passed)

    if self.time_left <= 0:
      self.game_over = True
      self.game_over_reason = 'Время вышло'   # ✅ на всякий случай выставляем причину
      pygame.mixer.music.stop()
      self._save_results()
      return

    self.all_sprites.update(self.screen_width, self.screen_height)

    hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True)
    for _ in hits:
      self.score += 10

      self.kills_count += 1
      if self.kills_count % 5 == 0:
        self.lives += 1

      enemy = Enemy(self.screen_width)
      self.all_sprites.add(enemy)
      self.enemies.add(enemy)

    # ❗ ИСПРАВЛЕНИЕ №3 (по логике):
    # Проверка столкновения игрока с врагами была ВНУТРИ `for _ in hits:`,
    # поэтому срабатывала только в тот кадр, когда пуля попала во врага.
    # Её надо вынести из цикла — проверять каждый кадр.
    play_hits = pygame.sprite.spritecollide(self.player, self.enemies, True)
    for _ in play_hits:
      self.lives -= 1
      enemy = Enemy(self.screen_width)
      self.all_sprites.add(enemy)
      self.enemies.add(enemy)

      if self.lives <= 0:
        self.lives = 0
        self.game_over = True
        self.game_over_reason = 'Жизни закончились'
        pygame.mixer.music.stop()
        self._save_results()
        return

  def _save_results(self):
    now = datetime.datetime.now()
    line = f"{now} | Время: {self.game_duration}сек | Очки: {self.score}\n"
    with open("result.txt", "a", encoding="utf-8") as file:
      file.write(line)

  def _draw(self):
    self.screen.fill((40, 44, 52))

    if self.is_menu:
      promt_text = self.font.render(
          'Сколько секунд будете играть?', True, (255, 255, 255)
      )

      input_surface = self.big_font.render(
          self.input_text + '|', True, (97, 175, 239)
      )

      hint_text = pygame.font.SysFont("arial", 24).render(
          'Введите число и нажмите Enter', True, (171, 170, 191)
      )

      # ❗ ИСПРАВЛЕНИЕ №4:
      # Здесь вызывается self.screen_blit(...), но такого метода у класса Game нет —
      # будет AttributeError: 'Game' object has no attribute 'screen_blit'.
      # Нужно self.screen.blit(surface, rect).
      self.screen.blit(
          promt_text,
          promt_text.get_rect(
              center=(self.screen_width // 2, self.screen_height // 2 - 50)
          ),
      )

      self.screen.blit(
          input_surface,
          input_surface.get_rect(
              center=(self.screen_width // 2, self.screen_height // 2 + 10)
          ),
      )

      self.screen.blit(
          hint_text,
          hint_text.get_rect(
              center=(self.screen_width // 2, self.screen_height // 2 + 70)
          ),
      )
      pygame.display.flip()
      return

    self.all_sprites.draw(self.screen)

    score_text = self.font.render(f"Счет: {self.score}", True, (152, 195, 121))
    lives_text = self.font.render(f'Жизни: {self.lives}', True, (224, 100, 117))
    self.screen.blit(lives_text, (15, 60))

    time_text = self.font.render(
        f"Время: {self.time_left:.1f}c", True, (229, 192, 123)
    )
    self.screen.blit(score_text, (15, 15))
    self.screen.blit(time_text, (self.screen_width - 230, 15))

    if self.game_over:
      over_text = self.big_font.render(self.game_over_reason, True, (224, 100, 177))
      final_score = self.font.render(
          f"Итоговый счет: {self.score}", True, (255, 255, 255)
      )
      self.screen.blit(
          over_text,
          over_text.get_rect(
              center=(self.screen_width // 2, self.screen_height // 2 - 30)
          ),
      )
      self.screen.blit(
          final_score,
          final_score.get_rect(
              center=(self.screen_width // 2, self.screen_height // 2 + 20)
          ),
      )

    pygame.display.flip()


if __name__ == "__main__":
  game = Game(30)
  game.run()