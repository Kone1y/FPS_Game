# game/audio_manager.py
import os
import pygame
from game.constants import SOUND_ENABLED


class AudioManager:
    def __init__(self):
        self.sounds = {}
        if SOUND_ENABLED:
            try:
                pygame.mixer.init()
            except pygame.error:
                pass

    def load_sound(self, name, filepath):
        if not SOUND_ENABLED:
            return
        if not os.path.exists(filepath):
            return
        try:
            self.sounds[name] = pygame.mixer.Sound(filepath)
        except (pygame.error, FileNotFoundError):
            pass

    def play(self, name):
        if name in self.sounds:
            try:
                self.sounds[name].play()
            except (pygame.error, Exception):
                pass
