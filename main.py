import shutil

import pygame
from pygame import draw, display
from time import time
from json import JSONDecodeError, dumps, loads
import eg
from eg import render_text
import sys
import ctypes
import os
import pathlib
import builtin_saves
from threading import Thread
from tkinter.filedialog import asksaveasfilename, askopenfilename

print(os.getcwd())


# Post Mortem Edit: This code was retrieved from stack overflow
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


pygame.init()
home_path = os.path.join(pathlib.Path.home(), "Cake Baker")
config = os.path.join(pathlib.Path.home(), "Cake Baker", "config.json")
save_folder = os.path.join(home_path, "saves")

try:
    os.mkdir(os.path.join(pathlib.Path.home(), "Cake Baker"))
except FileExistsError:
    pass
try:
    os.mkdir(os.path.join(pathlib.Path.home(), "Cake Baker", "saves"))
except FileExistsError:
    pass

if not os.path.exists(config):
    with open(config, "w") as fp:
        data = dict()
        fp.write(dumps(data))

with open(config, "r") as fp:
    try:
        data = loads(fp.read())
    except JSONDecodeError:
        data = dict()
    fullscreen_on_start = data.get("fullscreen_on_start", False)
    auto_save = data.get("auto_save", False)
    auto_load = data.get("auto_load", False)
    current_save = data.get("current_save", None)
    volume = data.get("volume", 4)

START = "START"
MAIN = "MAIN"
INGREDIENT = "INGREDIENT"
UPGRADE = "UPGRADE"
NEI = "NOT_ENOUGH_INGREDIENTS"
# Nem stands for not enough money
NEM_INGREDIENT = "NOT_ENOUGH_MONEY_INGREDIENT"
NEM_UPGRADE = "NOT_ENOUGH_MONEY_UPGRADE"
NEC = "NOT_ENOUGH_CAKE"
ERROR = "ERROR"
LOAD = "LOAD"
SAVE = "SAVE"
SAVE_INPUT = "SAVE_INPUT"
SETTINGS = "SETTINGS"
MAIN_MENU = "MAIN_MENU"

upgrade_page = 0
error_text = ""
window = pygame.display.set_mode((1280, 720), flags=pygame.SCALED | pygame.RESIZABLE)

lastglobalstate = None
running = True
globalstate = START
laststate = None
pygame.display.set_caption("Cake Baker")
pygame.display.set_icon(pygame.image.load(resource_path("icon.ico")))

font_filename = resource_path("assets/VCR_OSD_MONO.ttf")

fontxlarge = pygame.font.Font(font_filename, 100)
fontlarge = pygame.font.Font(font_filename, 75)
font = pygame.font.Font(font_filename, 64)
fontmediumsmall = pygame.font.Font(font_filename, 43)
fontsmall = pygame.font.Font(font_filename, 32)
fontxsmall = pygame.font.Font(font_filename, 24)
fontxxsmall = pygame.font.Font(pygame.font.get_default_font(), 12)

pygame.mixer.music.load(resource_path("assets/music.wav"), "wav")
sound_5 = pygame.image.load(resource_path("assets/sound_5.png"))
sound_4 = pygame.image.load(resource_path("assets/sound_4.png"))
sound_3 = pygame.image.load(resource_path("assets/sound_3.png"))
sound_2 = pygame.image.load(resource_path("assets/sound_2.png"))
sound_1 = pygame.image.load(resource_path("assets/sound_1.png"))
start_group = eg.DrawGroup()
main_menu_group = eg.DrawGroup()
load_group = eg.DrawGroup()
save_group = eg.DrawGroup()

# LOAD SCREEN
startText = eg.Label(window, render_text("Cake Baker", fontxlarge), 0, 0, draw_groups=(start_group,))
startText.center = (640, 90)

startCaption = eg.Label(window, render_text("Version Beta 0.5.3", fontxsmall), 0, 0, draw_groups=(start_group,))
startCaption.center = (640, 640)


# --------------------------------------------------------------------------------------------


class Item:
    def __init__(self, smallpos, smallimage: pygame.surface.Surface, largepos,
                 largeimage: pygame.surface.Surface, price):
        self.largeimage = largeimage
        self.smallimage = smallimage

        self.largeimagepos = largepos
        self.smallimagepos = smallpos

        self.largeimagesize = largeimage.get_size()

        self.price = price
        self.price_text = render_text("Price", fontsmall, underline=True)
        self.price_rect = self.price_text.get_rect()
        self.price_rect.center = (self.largeimagepos[0] + self.largeimage.get_size()[0] / 2,
                                  self.largeimagepos[1] + self.largeimage.get_size()[1] + fontsmall.get_linesize() / 2)
        self.actual_price_text = None
        self.actual_price_rect = None

        self.render_price_label()

        self._amount = 0
        self.amount_text = render_text("Amount", fontxsmall, underline=True)
        self.amount_rect = self.amount_text.get_rect()
        self.amount_rect.center = (self.smallimagepos[0] + self.smallimage.get_size()[0] / 2,
                                   self.smallimagepos[1] + self.smallimage.get_size()[
                                       1] + fontxsmall.get_linesize() / 2)
        self.actual_amount_text = None
        self.actual_amount_rect = None

        self.price_addition_multiplier = 1
        self.price_addition = 20
        self.total_amount = 0

        self.render_amount_label()

    @property
    def amount(self):
        return self._amount

    @amount.setter
    def amount(self, value):
        if value > self._amount:
            self.total_amount += value - self._amount
        self._amount = value

    def render_amount_label(self):
        text = render_text(str(self._amount), fontxsmall)

        if text != self.actual_amount_text:
            self.actual_amount_text = text
            self.actual_amount_rect = self.actual_amount_text.get_rect()
            self.actual_amount_rect.center = (self.smallimagepos[0] + self.smallimage.get_size()[0] / 2,
                                              self.smallimagepos[1] + self.smallimage.get_size()[
                                                  1] + fontxsmall.get_linesize() / 2 + fontxsmall.get_linesize())

    def render_price_label(self):
        text = render_text(str(self.price), fontsmall)
        if text != self.actual_price_text:
            self.actual_price_text = text
            self.actual_price_rect = self.actual_price_text.get_rect()
            self.actual_price_rect.center = (self.largeimagepos[0] + self.largeimage.get_size()[0] / 2,
                                             self.largeimagepos[1] + self.largeimage.get_size()[
                                                 1] + fontsmall.get_linesize() / 2 + fontsmall.get_linesize())

    def clicked(self):
        rect = self.largeimage.get_rect()
        rect.topleft = self.largeimagepos
        return rect.collidepoint(*pygame.mouse.get_pos())

    def drawlarge(self):
        if self.price * 10 != round(self.price * 10):
            self.price = round(self.price * 10) / 10
        if int(self.price) == self.price:
            self.price = int(self.price)
        self.render_price_label()
        window.blit(self.largeimage, self.largeimagepos)
        window.blit(self.price_text, self.price_rect)
        window.blit(self.actual_price_text, self.actual_price_rect)

    def drawsmall(self):
        if self._amount * 10 != round(self._amount * 10):
            self.amount = round(self._amount * 10) / 10
        if int(self._amount) == self._amount:
            self.amount = int(self._amount)
        self.render_amount_label()
        window.blit(self.smallimage, self.smallimagepos)
        window.blit(self.amount_text, self.amount_rect)
        window.blit(self.actual_amount_text, self.actual_amount_rect)


class Stopwatch:
    def __init__(self):
        self.start_time = 0

    def start(self):
        self.start_time = time()

    @property
    def elapsed_time(self):
        return time() - self.start_time


class BorderedRectangle:
    def __init__(self, border_rect: pygame.Rect, background_color, border_color, border_thickness: int,
                 border_radius=0):
        self.border_radius = border_radius
        self.background_color = background_color
        self.border_color = border_color
        self.border_rect = border_rect
        self.rect = pygame.Rect(border_rect.x + border_thickness, border_rect.y + border_thickness,
                                border_rect.width - border_thickness * 2, border_rect.height - border_thickness * 2)

    def draw(self):
        draw.rect(window, self.border_color, self.border_rect, border_radius=self.border_radius)
        draw.rect(window, self.background_color, self.rect, border_radius=self.border_radius)

    def collidepoint(self, x, y):
        return self.border_rect.collidepoint(x, y)


MIDDLE = "MIDDLE"
TOP = "TOP"
BOTTOM = "BOTTOM"
LEFT = "LEFT"
RIGHT = "RIGHT"


class LabeledBorderedRectangle(BorderedRectangle):
    def __init__(self, border_rect: pygame.Rect, background_color, border_color, border_thickness: int,
                 text: pygame.surface.Surface, border_radius=0, alignmentx=MIDDLE, alignmenty=MIDDLE,
                 text_rect=None):
        super().__init__(border_rect, background_color, border_color, border_thickness, border_radius)
        self.text_rect: pygame.Rect = text_rect
        self.text = text
        assert alignmentx in (MIDDLE, LEFT, RIGHT), "alignmentx has to be MIDDLE, LEFT or RIGHT"
        assert alignmenty in (MIDDLE, TOP, BOTTOM), "alignmenty has to be MIDDLE, TOP or BOTTOM"
        if text_rect is None:
            text_rect = text.get_rect()
            if alignmentx == MIDDLE:
                text_rect.centerx = self.rect.centerx
            elif alignmentx == LEFT:
                text_rect.left = self.rect.left
            elif alignmentx == RIGHT:
                text_rect.right = self.rect.right

            if alignmenty == MIDDLE:
                text_rect.centery = self.rect.centery
            elif alignmenty == TOP:
                text_rect.top = self.rect.top
            elif alignmenty == BOTTOM:
                text_rect.bottom = self.rect.bottom

            self.text_rect = text_rect

    def draw(self):
        super().draw()
        window.blit(self.text, self.text_rect)


stopwatch = Stopwatch()

stopwatch.start()

# TOP IMAGES
small_factor = 0.5
offset = 55.285715

# BUTTER
filename = resource_path("assets/butter.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 0.927)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
butter = Item((30, 70), small, (30,
                                100 + small.get_size()[1] + fontxsmall.get_linesize() * 2), large, 150)
lastitem = butter

# EGG
filename = resource_path("assets/egg.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 0.927)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
lastitem = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset, 70), small,
                (lastitem.largeimagepos[0] + lastitem.largeimage.get_size()[0] + 30,
                 100 + small.get_size()[1] + fontxsmall.get_linesize() * 2),
                large, 50)
egg = lastitem
egg.price_addition = 1

# FLOUR
filename = resource_path("assets/flour.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 0.927)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
lastitem = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset, 70), small,
                (lastitem.largeimagepos[0] + lastitem.largeimage.get_size()[0] + 30,
                 100 + small.get_size()[1] + fontxsmall.get_linesize() * 2), large, 400)
flour = lastitem

# SUGAR
filename = resource_path("assets/sugar.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 0.927)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
lastitem = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset, 70), small,
                (lastitem.largeimagepos[0] + lastitem.largeimage.get_size()[0] + 30,
                 100 + small.get_size()[1] + fontxsmall.get_linesize() * 2), large, 100)
sugar = lastitem

# VANILLA EXTRACT
filename = resource_path("assets/vanilla-extract.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 0.927)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
lastitem = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset, 70), small,
                (lastitem.largeimagepos[0] + lastitem.largeimage.get_size()[0] + 30,
                 100 + small.get_size()[1] + fontxsmall.get_linesize() * 2), large, 175)
vanilla_extract = lastitem

# BAKING POWDER
filename = resource_path("assets/baking-powder.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 0.927)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
baking_powder = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset, 70), small,
                     (lastitem.largeimagepos[0] + lastitem.largeimage.get_size()[0] + 30,
                      100 + small.get_size()[1] + fontxsmall.get_linesize() * 2), large, 150)

lastitem = baking_powder

# CAKE PRICE SETTING
butter.cake_price = 0.2
egg.cake_price = 4
flour.cake_price = 0.1
sugar.cake_price = 0.2
vanilla_extract.cake_price = 0.5
baking_powder.cake_price = 0.2

# CAKE
filename = resource_path("assets/cake.png")
large = pygame.image.load(filename)
medium = pygame.image.load(filename)
small = pygame.image.load(filename)
scale_factor = baking_powder.smallimage.get_size()[1] / small.get_size()[1]
medium_scale_factor = baking_powder.largeimage.get_size()[1] / medium.get_size()[1]

small = pygame.transform.rotozoom(small, 0, scale_factor)
medium = pygame.transform.rotozoom(medium, 0, medium_scale_factor)
cake = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset, 70), small, (0, 0), large, 0)
cake.mediumimage = medium

lastitem = cake

# MONEY
filename = resource_path("assets/money.png")
large = pygame.transform.rotozoom(pygame.image.load(filename), 0, 1)
small = pygame.transform.rotozoom(pygame.image.load(filename), 0, small_factor)
money = Item((lastitem.smallimagepos[0] + lastitem.smallimage.get_size()[0] + offset,
              cake.smallimagepos[1] + cake.smallimage.get_size()[1] - small.get_size()[1]), small, (0, 0), large, 0)
lastitem = money

# AMOUNT SETTING
butter.amount = 0.2
egg.amount = 4
flour.amount = 0.1
sugar.amount = 0.2
vanilla_extract.amount = 0.5
baking_powder.amount = 0.2
# --------------------------------------------------------------------------------------------
print(money.smallimage.get_size())

print(money.smallimagepos[0], 1250 - money.smallimage.get_size()[0])

ingredient_shop = eg.Image(window, pygame.image.load(resource_path("assets/ingredient-shop.png")), 0, 0)
ingredient_shop.scale_by(0.7)
ingredient_shop.bottomleft = (30, 690)

close_btn_rect = pygame.Rect(33, 563, 244, 124)
close_btn = LabeledBorderedRectangle(close_btn_rect, (8, 160, 69), "black", 10, render_text("Kitchen", fontmediumsmall),
                                     15)

close_btn_alternate_rect = pygame.Rect(1003, 563, 244, 124)
close_btn_alternate = LabeledBorderedRectangle(close_btn_alternate_rect, (8, 160, 69), "black", 10,
                                               render_text("Kitchen", fontmediumsmall),
                                               15)

main_title = font.render("Home", True, (255, 255, 255))
main_title_rect = main_title.get_rect()
main_title_rect.center = (640, font.get_linesize() / 2)

ingredient_shop_title = font.render("Ingredient Shop", True, (255, 255, 255))
ingredient_shop_title_rect = ingredient_shop_title.get_rect()
ingredient_shop_title_rect.center = (640, font.get_linesize() / 2)

# NEM stands for not enough money
nem = eg.Label(window, render_text("Insufficient Funds", fontlarge, "red"), 0, 0)
nem.center = (640, 360)

oven = eg.Image(window, pygame.image.load(resource_path("assets/oven.png")), 0, 0)
oven.scale_by(ingredient_shop.image.get_size()[0] / oven.image.get_size()[0])
oven.bottomleft = (ingredient_shop.topleft[0], ingredient_shop.topleft[1] - 15)

progress_bar_outline_surf = pygame.Surface((1280, 720), pygame.SRCALPHA)
progress_bar_outline_surf_rect = progress_bar_outline_surf.get_rect()

progress_bar_outline_rect = pygame.Rect(0, 0, oven.width, 30)
progress_bar_outline_rect.bottomleft = oven.topleft[0], oven.topleft[1] - 10

progress_bar_superoutline_rect = pygame.Rect(progress_bar_outline_rect.topleft[0] - 15,
                                             progress_bar_outline_rect.topleft[1] - 15,
                                             progress_bar_outline_rect.size[0] + 30,
                                             progress_bar_outline_rect.size[1] + 30)

progress_bar = eg.Rectangle(window, (255, 127, 0), 0, 0, 0, 30)
progress_bar.bottomleft = (progress_bar_outline_rect.bottomleft[0] + 5, progress_bar_outline_rect.bottomleft[1])

progress_bar_back = eg.Rectangle(window, (127, 127, 127), 0, 0, oven.width, 30)
progress_bar_back.bottomleft = progress_bar_outline_rect.bottomleft

base = 520

recipe_rect = eg.LabeledBorderedRectangle.init_text_from_surface(
    window, render_text("Ingredients", fontsmall, (0, 0, 0), True),
    (246, 255, 153), 0, 0, 270, base + 20 - progress_bar.topleft[1],
    10, "black", 15, alignmenty=TOP, paddingy=0
)

recipe_rect.bottomleft = (ingredient_shop.bottomright[0] + 10,
                          ingredient_shop.bottomright[1])

recipe = """• 0.2 Butter
• 4 Eggs
• 0.1 Flour
• 0.2 Sugar
• 0.5 Vanilla 
  Extract
• 0.2 Baking
  Powder"""

recipe_lines = []

recipe_rect.draw()

for i, line in enumerate(recipe.split("\n"), 1):
    text = fontsmall.render(line, True, (0, 0, 0))
    rect = text.get_rect()
    rect.topleft = (recipe_rect.in_rect.topleft[0], recipe_rect.label.y + i * fontsmall.get_linesize())
    recipe_lines.append((text, rect))

# nei stands for not enough ingredients
nei = eg.Label(window, render_text("Not Enough Ingredients", font, "red"), 0, 0)
nei.center = (640, 360)

progress_bar_running = False
percentage = 0

rect = pygame.Rect(0, 0, recipe_rect.in_rect.width, recipe_rect.in_rect.height)
rect.bottomleft = (recipe_rect.in_rect.topleft[0], recipe_rect.in_rect.topleft[1] - 10)
rect.height = 156
rect.bottomleft = (recipe_rect.in_rect.topleft[0], recipe_rect.in_rect.topleft[1] - 20)

sell_cake = LabeledBorderedRectangle(rect, (50, 200, 70), (0, 0, 0), 10, render_text("Sell Cake", fontmediumsmall),
                                     15, alignmenty=TOP)

sell_cake_img = pygame.image.load(resource_path("assets/cake.png"))
sell_cake_img = pygame.transform.rotozoom(sell_cake_img, 0,
                                          (recipe_rect.in_rect.width - 120) / sell_cake_img.get_width())

sell_cake_img_rect = sell_cake_img.get_rect()

sell_cake_img_rect.bottomleft = sell_cake.rect.bottomleft

sell_cake_img_rect.y -= 10
sell_cake_img_rect.x += 50

cake_sell_text = eg.Label(window, eg.render_text("Cake Sale Price", fontxsmall, underline=True), 0, 0)
cake_sell_text.topleft = sell_cake.rect.topright
cake_sell_text.x += 25

cake_sell_price_text = eg.Label(window, eg.render_text("1500", fontxsmall), 0, 0)
cake_sell_price_text.midtop = cake_sell_text.midbottom

upgrade_shop = pygame.transform.rotozoom(pygame.image.load(resource_path("assets/upgrade-shop.png")), 0, 0.7)
upgrade_shop_rect = upgrade_shop.get_rect()
upgrade_shop_rect.bottomright = (1250, 690)

start_screen_img = eg.Image(window, pygame.image.load(resource_path("assets/cake.png")), 0, 0, draw_groups=(start_group,))
start_screen_img.scale_by(700 / start_screen_img.image.get_width())
start_screen_img.center = 640, 360


# OVEN
oven.level = 0  # out of 45
upgrade_oven = eg.Image(window, oven.image, 30, 0)
upgrade_oven.centery = 360

faster_oven_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Faster Oven",
                                                                                         fontmediumsmall
                                                                                         ),
                                                                     (8, 160, 69), 0, 0,
                                                                     render_text("Faster Oven",
                                                                                 fontmediumsmall).get_width() + 20,
                                                                     upgrade_oven.height / 2,
                                                                     10, border_radius=15)
faster_oven_btn.topleft = upgrade_oven.topright
faster_oven_btn.x += 10
faster_oven_btn.y += 15

faster_oven_label = eg.Label(window, render_text("Level: 0", fontsmall), 0, 0)
faster_oven_label.bottom = upgrade_oven.bottom - 15
faster_oven_label.centerx = faster_oven_btn.centerx

oven.faster_price = 1
faster_oven_price_label = eg.Label(window, render_text(f"Price: {oven.faster_price} Cakes", fontsmall), 0, 0)
faster_oven_price_label.bottom = faster_oven_label.top
faster_oven_price_label.centerx = faster_oven_btn.centerx

nec = eg.Label(window, render_text("Not Enough Cake", fontlarge, "red"), 0, 0)
nec.center = 640, 360

faster_oven_max_label = eg.Label(window, render_text("Max Level", fontmediumsmall), 0, 0)
faster_oven_max_label.center = faster_oven_btn.center

auto_oven_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Auto Oven", fontmediumsmall),
                                                                   (8, 160, 69), 0, 0,
                                                                   render_text("Auto Oven",
                                                                               fontmediumsmall).get_width() + 20,
                                                                   upgrade_oven.height / 2,
                                                                   10, border_radius=15)
auto_oven_btn.topleft = faster_oven_btn.topright
auto_oven_btn.x += 10

oven.auto = False
auto_oven_price_label = eg.Label(window, render_text(f"Price: 5 Cakes", fontsmall), 0, 0)
auto_oven_price_label.top = auto_oven_btn.bottom
auto_oven_price_label.centerx = auto_oven_btn.centerx

auto_oven_max_label = eg.Label(window, render_text("Auto Oven Bought", fontxsmall), 0, 0)
auto_oven_max_label.center = auto_oven_btn.center

# BUTTER
cheaper_butter = eg.Image(window, butter.largeimage, 30, 0)
cheaper_butter.centery = 360

cheaper_butter_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                        render_text("Cheaper Butter", fontmediumsmall),
                                                                        (8, 160, 69),
                                                                        0, 0,
                                                                        render_text("Cheaper Butter",
                                                                                    fontmediumsmall).get_width() + 20,
                                                                        cheaper_butter.height / 2,
                                                                        10, border_radius=15)
cheaper_butter_btn.topleft = cheaper_butter.topright
cheaper_butter_btn.x += 10
cheaper_butter_btn.y += 15

butter.cheaper_price = 1
cheaper_butter_price_label = eg.Label(window, render_text(f"Price: {butter.cheaper_price} Cakes", fontsmall), 0, 0)
cheaper_butter_price_label.top = cheaper_butter_btn.bottom
cheaper_butter_price_label.centerx = cheaper_butter_btn.centerx

butter.cheaper_level = 0

more_butter_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                     render_text("More Butter", fontmediumsmall),
                                                                     (8, 160, 69),
                                                                     0, 0,
                                                                     render_text("More Butter",
                                                                                 fontmediumsmall).get_width() + 20,
                                                                     cheaper_butter.height / 2,
                                                                     10, border_radius=15)
more_butter_btn.topleft = cheaper_butter_btn.topright
more_butter_btn.x += 10

butter.more_price = 3
more_butter_price_label = eg.Label(window, render_text(f"Price: {butter.more_price} Cakes", fontsmall), 0, 0)
more_butter_price_label.top = more_butter_btn.bottom
more_butter_price_label.centerx = more_butter_btn.centerx

butter.more_level = 0

# EGG
cheaper_egg = eg.Image(window, egg.largeimage, 30, 0)
cheaper_egg.centery = 360

cheaper_egg_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                     render_text("Cheaper Egg", fontmediumsmall),
                                                                     (8, 160, 69),
                                                                     0, 0,
                                                                     render_text("Cheaper Egg",
                                                                                 fontmediumsmall).get_width() + 20,
                                                                     cheaper_egg.height / 2,
                                                                     10, border_radius=15)
cheaper_egg_btn.topleft = cheaper_egg.topright
cheaper_egg_btn.x += 10
cheaper_egg_btn.y += 15

egg.cheaper_price = 1
cheaper_egg_price_label = eg.Label(window, render_text(f"Price: {egg.cheaper_price} Cakes", fontsmall), 0, 0)
cheaper_egg_price_label.top = cheaper_egg_btn.bottom
cheaper_egg_price_label.centerx = cheaper_egg_btn.centerx

egg.cheaper_level = 0

more_egg_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("More Egg", fontmediumsmall),
                                                                  (8, 160, 69),
                                                                  0, 0,
                                                                  render_text("More Egg",
                                                                              fontmediumsmall).get_width() + 20,
                                                                  cheaper_egg.height / 2,
                                                                  10, border_radius=15)
more_egg_btn.topleft = cheaper_egg_btn.topright
more_egg_btn.x += 10

egg.more_price = 3
more_egg_price_label = eg.Label(window, render_text(f"Price: {egg.more_price} Cakes", fontsmall), 0, 0)
more_egg_price_label.top = more_egg_btn.bottom
more_egg_price_label.centerx = more_egg_btn.centerx

egg.more_level = 0

# FLOUR
cheaper_flour = eg.Image(window, flour.largeimage, 30, 0)
cheaper_flour.centery = 360

cheaper_flour_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                       render_text("Cheaper Flour", fontmediumsmall),
                                                                       (8, 160, 69),
                                                                       0, 0,
                                                                       render_text("Cheaper Flour",
                                                                                   fontmediumsmall).get_width() + 20,
                                                                       cheaper_flour.height / 2,
                                                                       10, border_radius=15)
cheaper_flour_btn.topleft = cheaper_flour.topright
cheaper_flour_btn.x += 10
cheaper_flour_btn.y += 15

flour.cheaper_price = 1
cheaper_flour_price_label = eg.Label(window, render_text(f"Price: {flour.cheaper_price} Cakes", fontsmall), 0, 0)
cheaper_flour_price_label.top = cheaper_flour_btn.bottom
cheaper_flour_price_label.centerx = cheaper_flour_btn.centerx

flour.cheaper_level = 0

more_flour_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("More Flour", fontmediumsmall),
                                                                    (8, 160, 69),
                                                                    0, 0,
                                                                    render_text("More Flour",
                                                                                fontmediumsmall).get_width() + 20,
                                                                    cheaper_flour.height / 2,
                                                                    10, border_radius=15)
more_flour_btn.topleft = cheaper_flour_btn.topright
more_flour_btn.x += 10

flour.more_price = 3
more_flour_price_label = eg.Label(window, render_text(f"Price: {flour.more_price} Cakes", fontsmall), 0, 0)
more_flour_price_label.top = more_flour_btn.bottom
more_flour_price_label.centerx = more_flour_btn.centerx

flour.more_level = 0

# SUGAR
cheaper_sugar = eg.Image(window, sugar.largeimage, 30, 0)
cheaper_sugar.centery = 360

cheaper_sugar_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                       render_text("Cheaper Sugar", fontmediumsmall),
                                                                       (8, 160, 69),
                                                                       0, 0,
                                                                       render_text("Cheaper Sugar",
                                                                                   fontmediumsmall).get_width() + 20,
                                                                       cheaper_sugar.height / 2,
                                                                       10, border_radius=15)
cheaper_sugar_btn.topleft = cheaper_sugar.topright
cheaper_sugar_btn.x += 10
cheaper_sugar_btn.y += 15

sugar.cheaper_price = 1
cheaper_sugar_price_label = eg.Label(window, render_text(f"Price: {sugar.cheaper_price} Cakes", fontsmall), 0, 0)
cheaper_sugar_price_label.top = cheaper_sugar_btn.bottom
cheaper_sugar_price_label.centerx = cheaper_sugar_btn.centerx

sugar.cheaper_level = 0

more_sugar_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("More Sugar", fontmediumsmall),
                                                                    (8, 160, 69),
                                                                    0, 0,
                                                                    render_text("More Sugar",
                                                                                fontmediumsmall).get_width() + 20,
                                                                    cheaper_sugar.height / 2,
                                                                    10, border_radius=15)
more_sugar_btn.topleft = cheaper_sugar_btn.topright
more_sugar_btn.x += 10

sugar.more_price = 3
more_sugar_price_label = eg.Label(window, render_text(f"Price: {sugar.more_price} Cakes", fontsmall), 0, 0)
more_sugar_price_label.top = more_sugar_btn.bottom
more_sugar_price_label.centerx = more_sugar_btn.centerx

sugar.more_level = 0
# VANILLA EXTRACT
cheaper_vanilla_extract = eg.Image(window, vanilla_extract.largeimage, 30, 0)
cheaper_vanilla_extract.centery = 360

cheaper_vanilla_extract_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                                 render_text("Cheaper Vanilla Extract",
                                                                                             fontmediumsmall),
                                                                                 (8, 160, 69),
                                                                                 0, 0,
                                                                                 render_text("Cheaper Vanilla Extract",
                                                                                             fontmediumsmall
                                                                                             ).get_width() + 20,
                                                                                 cheaper_vanilla_extract.height / 2,
                                                                                 10, border_radius=15)
cheaper_vanilla_extract_btn.topleft = cheaper_vanilla_extract.topright
cheaper_vanilla_extract_btn.x += 10
cheaper_vanilla_extract_btn.y += 15

vanilla_extract.cheaper_price = 1
cheaper_vanilla_extract_price_label = eg.Label(window,
                                               render_text(f"Price: {vanilla_extract.cheaper_price} Cakes", fontsmall),
                                               0, 0)
cheaper_vanilla_extract_price_label.top = cheaper_vanilla_extract_btn.bottom
cheaper_vanilla_extract_price_label.centerx = cheaper_vanilla_extract_btn.centerx

vanilla_extract.cheaper_level = 0

more_vanilla_extract_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                              render_text("More Vanilla Extract",
                                                                                          fontmediumsmall),
                                                                              (8, 160, 69),
                                                                              0, 0,
                                                                              render_text("More Vanilla Extract",
                                                                                          fontmediumsmall
                                                                                          ).get_width() + 20,
                                                                              cheaper_vanilla_extract.height / 2,
                                                                              10, border_radius=15)
more_vanilla_extract_btn.topleft = cheaper_vanilla_extract_btn.topright
more_vanilla_extract_btn.x += 10

vanilla_extract.more_price = 3
more_vanilla_extract_price_label = eg.Label(window,
                                            render_text(f"Price: {vanilla_extract.more_price} Cakes", fontsmall), 0, 0)
more_vanilla_extract_price_label.top = more_vanilla_extract_btn.bottom
more_vanilla_extract_price_label.centerx = more_vanilla_extract_btn.centerx

vanilla_extract.more_level = 0
# BAKING POWDER
cheaper_baking_powder = eg.Image(window, baking_powder.largeimage, 30, 0)
cheaper_baking_powder.centery = 360

cheaper_baking_powder_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                               render_text("Cheaper Baking Powder",
                                                                                           fontmediumsmall),
                                                                               (8, 160, 69),
                                                                               0, 0,
                                                                               render_text("Cheaper Baking Powder",
                                                                                           fontmediumsmall
                                                                                           ).get_width() + 20,
                                                                               cheaper_baking_powder.height / 2,
                                                                               10, border_radius=15)
cheaper_baking_powder_btn.topleft = cheaper_baking_powder.topright
cheaper_baking_powder_btn.x += 10
cheaper_baking_powder_btn.y += 15

baking_powder.cheaper_price = 1
cheaper_baking_powder_price_label = eg.Label(window,
                                             render_text(f"Price: {baking_powder.cheaper_price} Cakes", fontsmall), 0,
                                             0)
cheaper_baking_powder_price_label.top = cheaper_baking_powder_btn.bottom
cheaper_baking_powder_price_label.centerx = cheaper_baking_powder_btn.centerx

baking_powder.cheaper_level = 0

more_baking_powder_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("More Baking Powder",
                                                                                                fontmediumsmall),
                                                                            (8, 160, 69),
                                                                            0, 0,
                                                                            render_text(
                                                                                "More Baking Powder", fontmediumsmall
                                                                            ).get_width() + 20,
                                                                            cheaper_baking_powder.height / 2,
                                                                            10, border_radius=15)
more_baking_powder_btn.topleft = cheaper_baking_powder_btn.topright
more_baking_powder_btn.x += 10

baking_powder.more_price = 3
more_baking_powder_price_label = eg.Label(window, render_text(f"Price: {baking_powder.more_price} Cakes", fontsmall), 0,
                                          0)
more_baking_powder_price_label.top = more_baking_powder_btn.bottom
more_baking_powder_price_label.centerx = more_baking_powder_btn.centerx

baking_powder.more_level = 0
# EXPENSIVE CAKES
expensive_cakes = eg.Image(window, cake.mediumimage, 30, 0)
expensive_cakes.centery = 360

expensive_cakes_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Expensive Cakes",
                                                                                             fontmediumsmall),
                                                                         (8, 160, 69),
                                                                         0, 0,
                                                                         render_text("Expensive Cakes",
                                                                                     fontmediumsmall).get_width() + 20,
                                                                         expensive_cakes.height / 2,
                                                                         10, border_radius=15)
expensive_cakes_btn.topleft = expensive_cakes.topright
expensive_cakes_btn.x += 10
expensive_cakes_btn.y += 15

expensive_cakes_price = 1
expensive_cakes_price_label = eg.Label(window, render_text(f"Price: {expensive_cakes_price} Cakes", fontsmall), 0, 0)
expensive_cakes_price_label.top = expensive_cakes_btn.bottom
expensive_cakes_price_label.centerx = expensive_cakes_btn.centerx

expensive_cakes_level = 0

saves = []


def search_saves():
    saves.clear()
    y = 70
    for save_file in os.listdir(save_folder):
        save_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text(save_file, fontsmall),
                                                                      (102, 102, 102),
                                                                      10, y,
                                                                      render_text(
                                                                          save_file, fontsmall
                                                                      ).get_width() + 30,
                                                                      50, 5, border_radius=5)
        save_btn.filename = save_file
        saves.append(save_btn)
        y += 60


search_saves()

back_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text(" Back to\nmain menu", fontsmall),
                                                              (8, 160, 69), 0, 0,
                                                              render_text(" Back to\nmain menu",
                                                                          fontsmall).get_width() + 40, 100,
                                                              10, border_radius=15, draw_groups=(load_group, save_group))
back_btn.bottomright = 1270, 710

restart_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Restart Game", fontsmall),
                                                                 (8, 160, 69), 0, 70,
                                                                 render_text("Restart Game",
                                                                             fontsmall).get_width() + 40, 50,
                                                                 5, border_radius=15)
restart_btn.left = 10

fullscreen_label = eg.Label(window, render_text("Fullscreen:", fontsmall), 0, 0)
fullscreen_label.topleft = restart_btn.bottomleft
fullscreen_label.y += 30

fullscreen_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Turn On", fontsmall),
                                                                    (160, 0, 0), 0, 0,
                                                                    render_text("Turn On", fontsmall).get_width() + 40,
                                                                    50,
                                                                    5, border_radius=15)
fullscreen_btn.topleft = fullscreen_label.topright
fullscreen_btn.centery = fullscreen_label.centery

fullscreen_start_label = eg.Label(window, render_text("Fullscreen on Start:", fontsmall), 0, 0)
fullscreen_start_label.topleft = fullscreen_label.bottomleft
fullscreen_start_label.y += 30

fullscreen_start_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Turn On", fontsmall),
                                                                          (160, 0, 0), 0, 0,
                                                                          render_text("Turn On",
                                                                                      fontsmall).get_width() + 40, 50,
                                                                          5, border_radius=15)
fullscreen_start_btn.topleft = fullscreen_start_label.topright
fullscreen_start_btn.centery = fullscreen_start_label.centery

sandbox_label = eg.Label(window, render_text("Sandbox:", fontsmall), 0, 0)
sandbox_label.topleft = fullscreen_start_label.bottomleft
sandbox_label.y += 30

sandbox_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Turn On", fontsmall),
                                                                 (160, 0, 0), 0, 0,
                                                                 render_text("Turn On", fontsmall).get_width() + 40, 50,
                                                                 5, border_radius=15)
sandbox_btn.topleft = sandbox_label.topright
sandbox_btn.centery = sandbox_label.centery

auto_save_label = eg.Label(window, render_text("Auto Save:", fontsmall), 0, 0)
auto_save_label.topleft = sandbox_label.bottomleft
auto_save_label.y += 30

auto_save_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Turn On", fontsmall),
                                                                   (160, 0, 0), 0, 0,
                                                                   render_text("Turn On", fontsmall).get_width() + 40,
                                                                   50,
                                                                   5, border_radius=15)
auto_save_btn.topleft = auto_save_label.topright
auto_save_btn.centery = auto_save_label.centery

auto_load_label = eg.Label(window, render_text("Auto Load:", fontsmall), 0, 0)
auto_load_label.topleft = auto_save_label.bottomleft
auto_load_label.y += 30

auto_load_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Turn On", fontsmall),
                                                                   (160, 0, 0), 0, 0,
                                                                   render_text("Turn On", fontsmall).get_width() + 40,
                                                                   50,
                                                                   5, border_radius=15)
auto_load_btn.topleft = auto_load_label.topright
auto_load_btn.centery = auto_load_label.centery

game_label = eg.Label(window, render_text("Cake Baker", fontlarge), 0, 0, draw_groups=(main_menu_group,))
game_label.centerx = 640 - 64
game_label.top = 10

cake_image = eg.Image(window, pygame.image.load(resource_path("assets/cake.png")), 0, 0, draw_groups=(main_menu_group,))
cake_image.scale_by(game_label.height / cake_image.height)
cake_image.topleft = game_label.topright

copyright_caption = eg.Label(window,
                             render_text(
                                 "This software is provided to you by David Lukash-Alexeenko under Copyright © 2024",
                                 fontxxsmall),
                             0, 0, draw_groups=(start_group, main_menu_group))
copyright_caption.centerx = 640
copyright_caption.bottom = 715

play_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                              render_text("Play", fontmediumsmall),
                                                              (8, 160, 69),
                                                              0, 0,
                                                              300, 60,
                                                              5, border_radius=15, draw_groups=(main_menu_group,))
play_btn.centerx = 640
play_btn.top = game_label.bottom + 25

settings_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                  render_text("Settings", fontmediumsmall),
                                                                  (8, 160, 69),
                                                                  0, 0,
                                                                  300, 60,
                                                                  5, border_radius=15, draw_groups=(main_menu_group,))
settings_btn.topleft = play_btn.bottomleft
settings_btn.y += 10

create_save_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Save", fontmediumsmall),
                                                                     (8, 160, 69), 0, 0, 300, 60, 5, border_radius=15,
                                                                     draw_groups=(main_menu_group,))
create_save_btn.topleft = settings_btn.bottomleft
create_save_btn.y += 10

load_save_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Load Save", fontmediumsmall),
                                                                   (8, 160, 69), 0, 0, 300, 60, 5, border_radius=15,
                                                                   draw_groups=(main_menu_group,))
load_save_btn.topleft = create_save_btn.bottomleft
load_save_btn.y += 10

new_save_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("New Save", fontmediumsmall),
                                                                  (8, 160, 69), 0, 0,
                                                                  render_text("New Save",
                                                                              fontmediumsmall).get_width() + 35, 80, 10,
                                                                  border_radius=15, draw_groups=(save_group,))
new_save_btn.right = back_btn.left - 10
new_save_btn.centery = back_btn.centery

new_save_label = eg.Label(window, render_text("", fontmediumsmall), 0, 0)
new_save_label.center = 640, 360
save_name = ""

create_new_save_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Create", fontmediumsmall),
                                                                         (8, 160, 69), 0, 0,
                                                                         render_text("Create",
                                                                                     fontmediumsmall).get_width() + 35,
                                                                         80, 10, border_radius=15)

create_new_save_btn.bottomright = (1270, 710)
create_new_save_btn.right = back_btn.left - 10
create_new_save_btn.centery = back_btn.centery

next_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Next\nPage", fontmediumsmall),
                                                              (8, 160, 69), 0, 0,
                                                              render_text("Next\nPage",
                                                                          fontmediumsmall).get_width() + 35,
                                                              render_text("Next\nPage",
                                                                          fontmediumsmall).get_height() + 35,
                                                              10, border_radius=15)
next_btn.centery = close_btn_alternate_rect.centery
next_btn.right = close_btn_alternate_rect.left - 10

previous_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Previous\n  Page", fontmediumsmall),
                                                              (8, 160, 69), 0, 0,
                                                              render_text("Previous\n  Page",
                                                                          fontmediumsmall).get_width() + 35,
                                                              render_text("Previous\n  Page",
                                                                          fontmediumsmall).get_height() + 35,
                                                              10, border_radius=15)
previous_btn.centery = close_btn_alternate_rect.centery
previous_btn.left = ingredient_shop.right + 10


import_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window, render_text("Import Save", fontsmall),
                                                              (8, 160, 69), 0, 0,
                                                              render_text("Import Save",
                                                                          fontsmall).get_width() + 40, 100,
                                                              10, border_radius=15, draw_groups=(load_group,))
import_btn.topright = back_btn.topleft
import_btn.x -= 10

exit_btn = eg.LabeledBorderedRectangle.init_text_from_surface(window,
                                                                  render_text("Exit Game", fontmediumsmall),
                                                                  (8, 160, 69),
                                                                  0, 0,
                                                                  300, 60,
                                                                  5, border_radius=15, draw_groups=(main_menu_group,))
exit_btn.topleft = load_save_btn.bottomleft
exit_btn.y += 10

height = 50
volume_btn = eg.Image(window, sound_5, 0, 0)
volume_btn.scale_by(height / volume_btn.h)
volume_btn.topright = 1270, 10

cake_sell_account = 0
pending_state = None
title = "Kitchen"
nextstate = None
fullscreen = fullscreen_on_start
if fullscreen:
    window = pygame.display.set_mode((1280, 720),
                                     flags=pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
sandbox = False

clock = pygame.time.Clock()
globalstate = START
upgrade_page = 0


def settings_btn_clicked():
    global laststate
    global state
    global title
    laststate = state
    state = SETTINGS
    title = "Settings and Utilities"


def save(filename):
    global error_text
    global pending_state
    global current_save
    current_save = filename
    with open(filename, 'w') as file:
        result = dict(cake_sell_account=cake_sell_account,
                      money_amount=money.amount,
                      money_total_amount=money.total_amount,
                      cake_amount=cake.amount,
                      cake_total_amount=cake.total_amount,
                      oven_level=oven.level,
                      faster_oven_price=oven.faster_price,
                      expensive_cakes_level=expensive_cakes_level,
                      expensive_cakes_price=expensive_cakes_price,
                      auto_oven=oven.auto,
                      sandbox=sandbox)
        for item, name in zip((butter, egg, flour, sugar, vanilla_extract, baking_powder), "butter egg flour "
                                                                                           "sugar vanilla_extract "
                                                                                           "baking_powder".split()):
            result[name] = {
                "total_amount": item.total_amount,
                "amount": item.amount,
                "price": item.price,
                "price_addition": item.price_addition,
                "price_addition_multiplier": item.price_addition_multiplier,
                "cheaper_price": item.cheaper_price,
                "cheaper_level": item.cheaper_level,
                "more_price": item.more_price,
                "more_level": item.more_level
            }
        file.write(dumps(result, indent=4))


def update_progress_bar(percentage: int):
    if percentage == 0:
        progress_bar.width = 0
    else:
        maximum = oven.width - 10
        if percentage >= 100:
            progress_bar.width = maximum
        else:
            percentage = 100 / percentage
            progress_bar.width = maximum / percentage


def raw_load(json):
    global error_text
    global cake_sell_account
    global pending_state
    global expensive_cakes_level
    global expensive_cakes_price
    global sandbox
    global progress_bar_running
    progress_bar_running = False
    update_progress_bar(0)
    try:
        data = loads(json)
        cake_sell_account = data['cake_sell_account']
        money._amount = data["money_amount"]
        money.total_amount = data["money_total_amount"]
        cake._amount = data["cake_amount"]
        cake.total_amount = data["cake_total_amount"]
        oven.level = data["oven_level"]
        oven.faster_price = data["faster_oven_price"]
        expensive_cakes_level = data["expensive_cakes_level"]
        expensive_cakes_price = data["expensive_cakes_price"]
        oven.auto = data.get("oven.auto", False)
        sandbox = data.get("sandbox", False)
        for item, name in zip((butter, egg, flour, sugar, vanilla_extract, baking_powder),
                              "butter egg flour sugar vanilla_extract baking_powder".split(" ")):
            result = data[name]
            item._amount = result["amount"]
            item.total_amount = result["total_amount"]
            item.price = result["price"]
            item.price_addition = result["price_addition"]
            item.price_addition_multiplier = result["price_addition_multiplier"]
            item.cheaper_price = result.get("cheaper_price", 1)
            item.cheaper_level = result.get("cheaper_level", 0)
            item.more_price = result.get("more_price", 3)
            item.more_level = result.get("more_level", 0)
    except KeyError:
        stopwatch.start()
        error_text = "Your save seems to be corrupted\nIs it from a previous version\nYour save has been loaded to " \
                     "the fullest extent possible"
        pending_state = ERROR
    except JSONDecodeError:
        stopwatch.start()
        error_text = "Your save seems to be corrupted. It was unable to be loaded"
        pending_state = ERROR
    except IOError:
        stopwatch.start()
        error_text = "An error has occured when reading your save. Do you have an antivirus enabled?. Is your save " \
                     "open in another window?"
        pending_state = ERROR
    except Exception as e:
        if not isinstance(e, TypeError):
            stopwatch.start()
            error_text = e.__class__.__name__
            pending_state = ERROR


def load(filename):
    global current_save
    current_save = filename
    with open(filename, 'r') as file:
        raw_load(file.read())


def fade(state, halftime_func=None):
    global running
    global globalstate
    global title
    global window
    global fullscreen
    global percentage
    global progress_bar_running
    fade = pygame.Surface(window.get_size())
    fade.fill((0, 0, 0))
    seconds = 0.4
    alpha = 0
    while alpha <= 300:
        dt = clock.tick(60) / 1000
        #if not pygame.mixer.music.get_busy():
        #    pygame.mixer.music.play()
        if oven.auto:
            if all((butter.amount >= butter.cake_price,
                    sugar.amount >= sugar.cake_price,
                    vanilla_extract.amount >= vanilla_extract.cake_price,
                    egg.amount >= egg.cake_price,
                    flour.amount >= flour.cake_price,
                    baking_powder.amount >= baking_powder.cake_price
                    )):
                if not progress_bar_running:
                    butter.amount = (butter.amount * 10 - 2) / 10
                    sugar.amount = (sugar.amount * 10 - 2) / 10
                    vanilla_extract.amount = (vanilla_extract.amount * 10 - 5) / 10
                    egg.amount = (egg.amount * 10 - 40) / 10
                    flour.amount = (flour.amount * 10 - 1) / 10
                    baking_powder.amount = (baking_powder.amount * 10 - 2) / 10
                    progress_bar_running = True
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    if fullscreen:
                        fullscreen = False
                        window = pygame.display.set_mode((1280, 720),
                                                         flags=pygame.SCALED | pygame.RESIZABLE)
                    else:
                        fullscreen = True
                        window = pygame.display.set_mode((1280, 720),
                                                         flags=pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
        if not running:
            break
        if progress_bar_running:
            if percentage >= 100:
                cake.amount += 1
                progress_bar_running = False
                percentage = 0
            else:
                if oven.level > 0:
                    percentage += 100 / (5 - oven.level / 10) * dt
                else:
                    percentage += 20 * dt
            update_progress_bar(percentage)
        fade.set_alpha(alpha)
        alpha += 300 / (seconds / 2) * dt
        do_state(globalstate, False)
        window.blit(fade, (0, 0))
        pygame.display.flip()
    if not running:
        return
    if halftime_func is not None:
        halftime_func()
    globalstate = state
    alpha = 300
    while alpha >= 0:
        dt = clock.tick(60) / 1000
        #if not pygame.mixer.music.get_busy():
        #    pygame.mixer.music.play()
        if oven.auto:
            if all((butter.amount >= butter.cake_price,
                    sugar.amount >= sugar.cake_price,
                    vanilla_extract.amount >= vanilla_extract.cake_price,
                    egg.amount >= egg.cake_price,
                    flour.amount >= flour.cake_price,
                    baking_powder.amount >= baking_powder.cake_price
                    )):
                if not progress_bar_running:
                    butter.amount = (butter.amount * 10 - 2) / 10
                    sugar.amount = (sugar.amount * 10 - 2) / 10
                    vanilla_extract.amount = (vanilla_extract.amount * 10 - 5) / 10
                    egg.amount = (egg.amount * 10 - 40) / 10
                    flour.amount = (flour.amount * 10 - 1) / 10
                    baking_powder.amount = (baking_powder.amount * 10 - 2) / 10
                    progress_bar_running = True
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    if fullscreen:
                        fullscreen = False
                        window = pygame.display.set_mode((1280, 720),
                                                         flags=pygame.SCALED | pygame.RESIZABLE)
                    else:
                        fullscreen = True
                        window = pygame.display.set_mode((1280, 720),
                                                         flags=pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
        if not running:
            break
        if progress_bar_running:
            if percentage >= 100:
                cake.amount += 1
                progress_bar_running = False
                percentage = 0
            else:
                if oven.level > 0:
                    percentage += 100 / (5 - oven.level / 10) * dt
                else:
                    percentage += 20 * dt
            update_progress_bar(percentage)
        fade.set_alpha(alpha)
        alpha -= 300 / (seconds / 2) * dt
        do_state(globalstate, False)
        window.blit(fade, (0, 0))
        pygame.display.flip()


def do_state(state, _should_fade=True):
    global title
    window.fill((0, 120, 255))
    if state == START:
        start_group.draw()
        if _should_fade:
            if stopwatch.elapsed_time >= 3:
                fade(MAIN_MENU)
                return MAIN_MENU
    elif state == MAIN_MENU:
        main_menu_group.draw()
    elif state == ERROR:
        text = render_text(error_text, fontxsmall, "red")
        rect = text.get_rect()
        rect.center = (640, 360)
        window.blit(text, rect)
        if stopwatch.elapsed_time >= 5:
            return MAIN
    elif state == NEM_INGREDIENT:
        if lastglobalstate in (INGREDIENT, NEM_INGREDIENT):
            if stopwatch.elapsed_time >= 2:
                return INGREDIENT
            nem.draw()
        else:
            return lastglobalstate
    elif state == NEC:
        if lastglobalstate in (UPGRADE, NEC):
            if stopwatch.elapsed_time >= 2:
                return UPGRADE
            nec.draw()
        else:
            return lastglobalstate
    elif state == NEM_UPGRADE:
        if lastglobalstate in (UPGRADE, NEM_UPGRADE):
            if stopwatch.elapsed_time >= 2:
                return UPGRADE
            nem.draw()
        else:
            return lastglobalstate
    elif state == NEI:
        if stopwatch.elapsed_time >= 2:
            return MAIN
        nei.draw()
    elif state == LOAD:
        text = render_text(title, font)
        rect = text.get_rect()
        rect.center = (640, font.get_linesize() / 2)
        window.blit(text, rect)
        load_group.draw()
        for save_btn in saves:
            save_btn.draw()
    elif state == SAVE:
        text = render_text(title, font)
        rect = text.get_rect()
        rect.center = (640, font.get_linesize() / 2)
        window.blit(text, rect)
        save_group.draw()
        for save_btn in saves:
            save_btn.draw()
    elif state == SAVE_INPUT:
        new_save_label.draw()
        create_new_save_btn.draw()
        back_btn.draw()
        new_save_label.image = render_text(save_name, fontmediumsmall)
        new_save_label.center = 640, 360
        text = render_text(title, font)
        rect = text.get_rect()
        rect.center = (640, font.get_linesize() / 2)
        window.blit(text, rect)
    elif state == SETTINGS:
        back_btn.draw()
        text = render_text(title, font)
        rect = text.get_rect()
        rect.center = (640, font.get_linesize() / 2)
        window.blit(text, rect)
        restart_btn.draw()
        fullscreen_btn.draw()
        fullscreen_label.draw()
        volume_btn.draw()
        if fullscreen:
            fullscreen_btn.in_rect.color = 8, 160, 69
            fullscreen_btn.label.image = render_text("Turn Off", fontsmall)
        else:
            fullscreen_btn.in_rect.color = 160, 0, 0
            fullscreen_btn.label.image = render_text("Turn On", fontsmall)
        fullscreen_start_btn.draw()
        fullscreen_start_label.draw()
        if fullscreen_on_start:
            fullscreen_start_btn.in_rect.color = 8, 160, 69
            fullscreen_start_btn.label.image = render_text("Turn Off", fontsmall)
        else:
            fullscreen_start_btn.in_rect.color = 160, 0, 0
            fullscreen_start_btn.label.image = render_text("Turn On", fontsmall)
        sandbox_btn.draw()
        sandbox_label.draw()
        if sandbox:
            sandbox_btn.in_rect.color = 8, 160, 69
            sandbox_btn.label.image = render_text("Turn Off", fontsmall)
        else:
            sandbox_btn.in_rect.color = 160, 0, 0
            sandbox_btn.label.image = render_text("Turn On", fontsmall)
        auto_save_btn.draw()
        auto_save_label.draw()
        if auto_save:
            auto_save_btn.in_rect.color = 8, 160, 69
            auto_save_btn.label.image = render_text("Turn Off", fontsmall)
        else:
            auto_save_btn.in_rect.color = 160, 0, 0
            auto_save_btn.label.image = render_text("Turn On", fontsmall)
        auto_load_btn.draw()
        auto_load_label.draw()
        if auto_load:
            auto_load_btn.in_rect.color = 8, 160, 69
            auto_load_btn.label.image = render_text("Turn Off", fontsmall)
        else:
            auto_load_btn.in_rect.color = 160, 0, 0
            auto_load_btn.label.image = render_text("Turn On", fontsmall)
    else:
        butter.drawsmall()
        egg.drawsmall()
        flour.drawsmall()
        sugar.drawsmall()
        vanilla_extract.drawsmall()
        baking_powder.drawsmall()
        money.drawsmall()
        cake.drawsmall()
        text = render_text(title, font)
        rect = text.get_rect()
        rect.center = (640, font.get_linesize() / 2)
        window.blit(text, rect)
        if state == MAIN:
            title = "Kitchen"
            ingredient_shop.draw()
            progress_bar_back.draw()
            progress_bar.draw()
            draw.rect(progress_bar_outline_surf, (0, 120, 255, 255), progress_bar_superoutline_rect, 15,
                      progress_bar_outline_rect.height)
            draw.rect(progress_bar_outline_surf, (0, 0, 0, 255), progress_bar_outline_rect, 5,
                      progress_bar_outline_rect.height)
            window.blit(progress_bar_outline_surf, progress_bar_outline_surf_rect)
            oven.draw()
            recipe_rect.draw()
            for line in recipe_lines:
                window.blit(*line)
            sell_cake.draw()
            window.blit(sell_cake_img, sell_cake_img_rect)
            window.blit(upgrade_shop, upgrade_shop_rect)
            cake_sell_text.draw()
            cake_sell_price_text.draw()
            cake_sell_price_text.image = render_text(
                str(round(1500 + (cake_sell_account * (expensive_cakes_level + 1)), 1)), fontxsmall)
        elif state == INGREDIENT:
            title = "Ingredient Shop"
            close_btn.draw()
            butter.drawlarge()
            egg.drawlarge()
            flour.drawlarge()
            sugar.drawlarge()
            vanilla_extract.drawlarge()
            baking_powder.drawlarge()
            window.blit(upgrade_shop, upgrade_shop_rect)
        elif state == UPGRADE:
            close_btn_alternate.draw()
            ingredient_shop.draw()
            next_btn.draw()
            previous_btn.draw()
            if upgrade_page == 0:
                title = "Upgrade Shop <Page 1 out of 8>"
                upgrade_oven.draw()
                if oven.level < 44:
                    faster_oven_btn.draw()
                else:
                    faster_oven_max_label.draw()
                faster_oven_label.image = render_text(f"Level: {oven.level} / 45", fontsmall)
                faster_oven_price_label.image = render_text(f"Price: {oven.faster_price} Cakes", fontsmall)
                faster_oven_label.draw()
                faster_oven_price_label.draw()
                if oven.auto:
                    auto_oven_max_label.draw()
                else:
                    auto_oven_price_label.draw()
                    auto_oven_btn.draw()
            elif upgrade_page == 1:
                title = "Upgrade Shop <Page 2 out of 8>"
                cheaper_butter.draw()
                cheaper_butter_btn.draw()
                cheaper_butter_price_label.draw()
                cheaper_butter_price_label.image = render_text(f"Price: {butter.cheaper_price} Cakes", fontsmall)
                more_butter_btn.draw()
                more_butter_price_label.draw()
                more_butter_price_label.image = render_text(f"Price: {butter.more_price} Cakes", fontsmall)
            elif upgrade_page == 2:
                title = "Upgrade Shop <Page 3 out of 8>"
                cheaper_egg.draw()
                cheaper_egg_btn.draw()
                cheaper_egg_price_label.draw()
                cheaper_egg_price_label.image = render_text(f"Price: {egg.cheaper_price} Cakes", fontsmall)
                more_egg_btn.draw()
                more_egg_price_label.draw()
                more_egg_price_label.image = render_text(f"Price: {egg.more_price} Cakes", fontsmall)
            elif upgrade_page == 3:
                title = "Upgrade Shop <Page 4 out of 8>"
                cheaper_flour.draw()
                cheaper_flour_btn.draw()
                cheaper_flour_price_label.draw()
                cheaper_flour_price_label.image = render_text(f"Price: {flour.cheaper_price} Cakes", fontsmall)
                more_flour_btn.draw()
                more_flour_price_label.draw()
                more_flour_price_label.image = render_text(f"Price: {flour.more_price} Cakes", fontsmall)
            elif upgrade_page == 4:
                title = "Upgrade Shop <Page 5 out of 8>"
                cheaper_sugar.draw()
                cheaper_sugar_btn.draw()
                cheaper_sugar_price_label.draw()
                cheaper_sugar_price_label.image = render_text(f"Price: {sugar.cheaper_price} Cakes", fontsmall)
                more_sugar_btn.draw()
                more_sugar_price_label.draw()
                more_sugar_price_label.image = render_text(f"Price: {sugar.more_price} Cakes", fontsmall)
            elif upgrade_page == 5:
                title = "Upgrade Shop <Page 6 out of 8>"
                cheaper_vanilla_extract.draw()
                cheaper_vanilla_extract_btn.draw()
                cheaper_vanilla_extract_price_label.draw()
                cheaper_vanilla_extract_price_label.image = render_text(f"Price: {vanilla_extract.cheaper_price} Cakes",
                                                                        fontsmall)
                more_vanilla_extract_btn.draw()
                more_vanilla_extract_price_label.draw()
                more_vanilla_extract_price_label.image = render_text(f"Price: {vanilla_extract.more_price} Cakes",
                                                                     fontsmall)
            elif upgrade_page == 6:
                title = "Upgrade Shop <Page 7 out of 8>"
                cheaper_baking_powder.draw()
                cheaper_baking_powder_btn.draw()
                cheaper_baking_powder_price_label.draw()
                cheaper_baking_powder_price_label.image = render_text(f"Price: {baking_powder.cheaper_price} Cakes",
                                                                      fontsmall)
                more_baking_powder_btn.draw()
                more_baking_powder_price_label.draw()
                more_baking_powder_price_label.image = render_text(f"Price: {baking_powder.more_price} Cakes",
                                                                   fontsmall)
            elif upgrade_page == 7:
                title = "Upgrade Shop <Page 8 out of 8>"
                expensive_cakes.draw()
                expensive_cakes_btn.draw()
                expensive_cakes_price_label.draw()
                expensive_cakes_price_label.image = render_text(f"Price: {expensive_cakes_price} Cakes", fontsmall)
    return state


if auto_load and current_save is not None:
    load(current_save)

if len(sys.argv) >= 2:
    load(sys.argv[1])

while running:
    dt = clock.tick(60) / 1000
    state = globalstate
    #if not pygame.mixer.music.get_busy():
    #    pygame.mixer.music.play()
    if volume_btn.h != 50:
        volume_btn.scale_by(height / volume_btn.h)
    volume_btn.topright = 1270, 10
    if oven.auto:
        if all((butter.amount >= butter.cake_price,
                sugar.amount >= sugar.cake_price,
                vanilla_extract.amount >= vanilla_extract.cake_price,
                egg.amount >= egg.cake_price,
                flour.amount >= flour.cake_price,
                baking_powder.amount >= baking_powder.cake_price
                )):
            if not progress_bar_running:
                butter.amount = (butter.amount * 10 - 2) / 10
                sugar.amount = (sugar.amount * 10 - 2) / 10
                vanilla_extract.amount = (vanilla_extract.amount * 10 - 5) / 10
                egg.amount = (egg.amount * 10 - 40) / 10
                flour.amount = (flour.amount * 10 - 1) / 10
                baking_powder.amount = (baking_powder.amount * 10 - 2) / 10
                progress_bar_running = True
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                if fullscreen:
                    fullscreen = False
                    window = pygame.display.set_mode((1280, 720),
                                                     flags=pygame.SCALED | pygame.RESIZABLE)
                else:
                    fullscreen = True
                    window = pygame.display.set_mode((1280, 720),
                                                     flags=pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
            elif event.key == pygame.K_ESCAPE and state not in (MAIN_MENU, START):
                fade(MAIN_MENU)
                state = MAIN_MENU
            elif state == SAVE_INPUT:
                if pygame.key.name(event.key) in "qwertyuiopasdfghjklzxcvbnmQWERTYUIOPASDFGHJKLZXCVBNM1234567890":
                    save_name += pygame.key.name(event.key)
                elif event.key == pygame.K_BACKSPACE:
                    save_name = save_name[:len(save_name) - 1]
        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            if pygame.mouse.get_pressed()[0]:
                if globalstate == MAIN:
                    if settings_btn.collidepoint(*pos):
                        settings_btn_clicked()
                    elif ingredient_shop.collidepoint(*pos):
                        fade(INGREDIENT)
                        state = INGREDIENT
                    elif upgrade_shop_rect.collidepoint(*pos):
                        fade(UPGRADE)
                        state = UPGRADE
                    elif oven.collidepoint(*pos):
                        if all((butter.amount >= butter.cake_price,
                                sugar.amount >= sugar.cake_price,
                                vanilla_extract.amount >= vanilla_extract.cake_price,
                                egg.amount >= egg.cake_price,
                                flour.amount >= flour.cake_price,
                                baking_powder.amount >= baking_powder.cake_price
                                )):
                            if not progress_bar_running:
                                butter.amount = (butter.amount * 10 - 2) / 10
                                sugar.amount = (sugar.amount * 10 - 2) / 10
                                vanilla_extract.amount = (vanilla_extract.amount * 10 - 5) / 10
                                egg.amount = (egg.amount * 10 - 40) / 10
                                flour.amount = (flour.amount * 10 - 1) / 10
                                baking_powder.amount = (baking_powder.amount * 10 - 2) / 10
                                progress_bar_running = True
                                render_nei = False
                        else:
                            state = NEI
                            stopwatch.start()
                    elif sell_cake.collidepoint(*pos):
                        if cake.amount > 0:
                            cake.amount -= 1
                            money.amount += 1500 + (cake_sell_account * (expensive_cakes_level + 1))
                            money.amount = round(money.amount, 1)
                elif state == INGREDIENT:
                    if close_btn.collidepoint(*pos):
                        fade(MAIN)
                        state = MAIN
                    elif upgrade_shop_rect.collidepoint(*pos):
                        fade(UPGRADE)
                        state = UPGRADE
                    else:
                        for item in (butter, egg, flour, baking_powder, sugar, vanilla_extract):
                            pass
                            if item.clicked():
                                if money.amount >= item.price or sandbox:
                                    if item == egg:
                                        if not sandbox:
                                            money.amount = (money.amount * 1000 - item.price * 1000) / 1000
                                        item.amount += 1 + item.more_level
                                        item.price += round(item.total_amount / 2, 1) - (
                                                (item.cheaper_level + 1) ** 1.5)
                                        cake_sell_account += round(
                                            round(item.total_amount, 1) + ((item.cheaper_level + 1) ** 4), 1)
                                        item.price = round(item.price, 1)
                                    else:
                                        if not sandbox:
                                            money.amount = (money.amount * 1000 - item.price * 1000) / 1000
                                        item.amount += 1 + item.more_level
                                        item.price += round(
                                            item.price_addition * item.price_addition_multiplier / (
                                                    item.cheaper_level + 1) +
                                            item.total_amount, 1)

                                        item.price_addition_multiplier = (item.price_addition_multiplier * 1000 + 200) \
                                                                         / 1000
                                        cake_sell_account += item.price_addition * item.price_addition_multiplier
                                        cake_sell_account = round(cake_sell_account, 1)
                                        item.price = round(item.price, 1)
                                else:
                                    state = NEM_INGREDIENT
                                    stopwatch.start()
                elif state == UPGRADE:
                    if ingredient_shop.collidepoint(*pos):
                        fade(INGREDIENT)
                        state = INGREDIENT
                    elif close_btn_alternate.collidepoint(*pos):
                        fade(MAIN)
                        state = MAIN
                    elif next_btn.collidepoint(*pos):
                        def change():
                            global upgrade_page
                            upgrade_page = (upgrade_page + 1) % 8
                        fade(UPGRADE, change)
                    elif previous_btn.collidepoint(*pos):
                        def change():
                            global upgrade_page
                            upgrade_page = (upgrade_page - 1) % 8
                        fade(UPGRADE, change)
                    elif upgrade_page == 0:
                        if faster_oven_btn.collidepoint(*pos) and 45 > oven.level:
                            if sandbox:
                                oven.faster_price += 1
                                oven.level += 1
                            elif cake.amount >= oven.faster_price:
                                cake.amount -= oven.faster_price
                                oven.faster_price += 1
                                oven.level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                        elif auto_oven_btn.collidepoint(*pos):
                            if sandbox:
                                oven.auto = True
                            elif cake.amount >= 5:
                                cake.amount -= 5
                                oven.auto = True
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 1:
                        if cheaper_butter_btn.collidepoint(*pos):
                            if sandbox:
                                butter.cheaper_price += 1
                                butter.cheaper_level += 1
                                if butter.price - round(
                                        butter.price_addition * butter.price_addition_multiplier *
                                        butter.cheaper_level * butter.total_amount / 2,
                                        1) < 0:
                                    butter.price = 10
                                else:
                                    butter.price -= round(
                                        butter.price_addition * butter.price_addition_multiplier *
                                        butter.cheaper_level * butter.total_amount / 2,
                                        1)
                            elif cake.amount >= butter.cheaper_price:
                                cake.amount -= butter.cheaper_price
                                butter.cheaper_price += 1
                                butter.cheaper_level += 1
                                if butter.price - round(
                                        butter.price_addition * butter.price_addition_multiplier *
                                        butter.cheaper_level * butter.total_amount / 2,
                                        1) < 0:
                                    butter.price = 10
                                else:
                                    butter.price -= round(
                                        butter.price_addition * butter.price_addition_multiplier *
                                        butter.cheaper_level * butter.total_amount / 2,
                                        1)
                            else:
                                state = NEC
                                stopwatch.start()
                        elif more_butter_btn.collidepoint(*pos):
                            if sandbox:
                                butter.more_price += butter.more_level
                                butter.more_level += 1
                            elif cake.amount >= butter.more_price:
                                cake.amount -= butter.more_price
                                butter.more_price += butter.more_level
                                butter.more_level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 2:
                        if cheaper_egg_btn.collidepoint(*pos):
                            if sandbox:
                                egg.cheaper_price += 1
                                egg.cheaper_level += 1
                                if egg.price - round(
                                        egg.price_addition * egg.price_addition_multiplier *
                                        egg.cheaper_level * egg.total_amount,
                                        1) < 0:
                                    egg.price = 10
                                else:
                                    egg.price -= round(
                                        egg.price_addition * egg.price_addition_multiplier *
                                        egg.cheaper_level * egg.total_amount,
                                        1)
                            elif cake.amount >= egg.cheaper_price:
                                cake.amount -= egg.cheaper_price
                                egg.cheaper_price += 1
                                egg.cheaper_level += 1
                                if egg.price - round(
                                        egg.price_addition * egg.price_addition_multiplier *
                                        egg.cheaper_level * egg.total_amount,
                                        1) < 0:
                                    egg.price = 10
                                else:
                                    egg.price -= round(
                                        egg.price_addition * egg.price_addition_multiplier *
                                        egg.cheaper_level * egg.total_amount,
                                        1)
                            else:
                                state = NEC
                                stopwatch.start()
                        elif more_egg_btn.collidepoint(*pos):
                            if sandbox:
                                egg.more_price += egg.more_level
                                egg.more_level += 1
                            elif cake.amount >= egg.more_price:
                                cake.amount -= egg.more_price
                                egg.more_price += egg.more_level
                                egg.more_level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 3:
                        if cheaper_flour_btn.collidepoint(*pos):
                            if sandbox:
                                flour.cheaper_price += 1
                                flour.cheaper_level += 1
                                if flour.price - round(
                                        flour.price_addition * flour.price_addition_multiplier *
                                        flour.cheaper_level * flour.total_amount / 2,
                                        1) < 0:
                                    flour.price = 10
                                else:
                                    flour.price -= round(
                                        flour.price_addition * flour.price_addition_multiplier *
                                        flour.cheaper_level * flour.total_amount / 2,
                                        1)
                            elif cake.amount >= flour.cheaper_price:
                                cake.amount -= flour.cheaper_price
                                flour.cheaper_price += 1
                                flour.cheaper_level += 1
                                if flour.price - round(
                                        flour.price_addition * flour.price_addition_multiplier *
                                        flour.cheaper_level * flour.total_amount / 2,
                                        1) < 0:
                                    flour.price = 10
                                else:
                                    flour.price -= round(
                                        flour.price_addition * flour.price_addition_multiplier *
                                        flour.cheaper_level * flour.total_amount / 2,
                                        1)
                            else:
                                state = NEC
                                stopwatch.start()
                        elif more_flour_btn.collidepoint(*pos):
                            if sandbox:
                                flour.more_price += flour.more_level
                                flour.more_level += 1
                            elif cake.amount >= flour.more_price:
                                cake.amount -= flour.more_price
                                flour.more_price += flour.more_level
                                flour.more_level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 4:
                        if cheaper_sugar_btn.collidepoint(*pos):
                            if sandbox:
                                sugar.cheaper_price += 1
                                sugar.cheaper_level += 1
                                if sugar.price - round(
                                        sugar.price_addition * sugar.price_addition_multiplier *
                                        sugar.cheaper_level * sugar.total_amount / 2,
                                        1) < 0:
                                    sugar.price = 10
                                else:
                                    sugar.price -= round(
                                        sugar.price_addition * sugar.price_addition_multiplier *
                                        sugar.cheaper_level * sugar.total_amount / 2,
                                        1)
                            elif cake.amount >= sugar.cheaper_price:
                                cake.amount -= sugar.cheaper_price
                                sugar.cheaper_price += 1
                                sugar.cheaper_level += 1
                                if sugar.price - round(
                                        sugar.price_addition * sugar.price_addition_multiplier *
                                        sugar.cheaper_level * sugar.total_amount / 2,
                                        1) < 0:
                                    sugar.price = 10
                                else:
                                    sugar.price -= round(
                                        sugar.price_addition * sugar.price_addition_multiplier *
                                        sugar.cheaper_level * sugar.total_amount / 2,
                                        1)
                            else:
                                state = NEC
                                stopwatch.start()
                        elif more_sugar_btn.collidepoint(*pos):
                            if sandbox:
                                sugar.more_price += sugar.more_level
                                sugar.more_level += 1
                            elif cake.amount >= sugar.more_price:
                                cake.amount -= sugar.more_price
                                sugar.more_price += sugar.more_level
                                sugar.more_level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 5:
                        if cheaper_vanilla_extract_btn.collidepoint(*pos):
                            if sandbox:
                                vanilla_extract.cheaper_price += 1
                                vanilla_extract.cheaper_level += 1
                                if vanilla_extract.price - round(
                                        vanilla_extract.price_addition * vanilla_extract.price_addition_multiplier *
                                        vanilla_extract.cheaper_level * vanilla_extract.total_amount / 2,
                                        1) < 0:
                                    vanilla_extract.price = 10
                                else:
                                    vanilla_extract.price -= round(
                                        vanilla_extract.price_addition * vanilla_extract.price_addition_multiplier *
                                        vanilla_extract.cheaper_level * vanilla_extract.total_amount / 2,
                                        1)
                            elif cake.amount >= vanilla_extract.cheaper_price:
                                cake.amount -= vanilla_extract.cheaper_price
                                vanilla_extract.cheaper_price += 1
                                vanilla_extract.cheaper_level += 1
                                if vanilla_extract.price - round(
                                        vanilla_extract.price_addition * vanilla_extract.price_addition_multiplier *
                                        vanilla_extract.cheaper_level * vanilla_extract.total_amount / 2,
                                        1) < 0:
                                    vanilla_extract.price = 10
                                else:
                                    vanilla_extract.price -= round(
                                        vanilla_extract.price_addition * vanilla_extract.price_addition_multiplier *
                                        vanilla_extract.cheaper_level * vanilla_extract.total_amount / 2,
                                        1)
                            else:
                                state = NEC
                                stopwatch.start()
                        elif more_vanilla_extract_btn.collidepoint(*pos):
                            if sandbox:
                                vanilla_extract.more_price += vanilla_extract.more_level
                                vanilla_extract.more_level += 1
                            elif cake.amount >= vanilla_extract.more_price:
                                cake.amount -= vanilla_extract.more_price
                                vanilla_extract.more_price += vanilla_extract.more_level
                                vanilla_extract.more_level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 6:
                        if cheaper_baking_powder_btn.collidepoint(*pos):
                            if sandbox:
                                baking_powder.cheaper_price += 1
                                baking_powder.cheaper_level += 1
                                if baking_powder.price - round(
                                        baking_powder.price_addition * baking_powder.price_addition_multiplier *
                                        baking_powder.cheaper_level * baking_powder.total_amount / 2,
                                        1) < 0:
                                    baking_powder.price = 10
                                else:
                                    baking_powder.price -= round(
                                        baking_powder.price_addition * baking_powder.price_addition_multiplier *
                                        baking_powder.cheaper_level * baking_powder.total_amount / 2,
                                        1)
                            elif cake.amount >= baking_powder.cheaper_price:
                                cake.amount -= baking_powder.cheaper_price
                                baking_powder.cheaper_price += 1
                                baking_powder.cheaper_level += 1
                                if baking_powder.price - round(
                                        baking_powder.price_addition * baking_powder.price_addition_multiplier *
                                        baking_powder.cheaper_level * baking_powder.total_amount / 2,
                                        1) < 0:
                                    baking_powder.price = 10
                                else:
                                    baking_powder.price -= round(
                                        baking_powder.price_addition * baking_powder.price_addition_multiplier *
                                        baking_powder.cheaper_level * baking_powder.total_amount / 2,
                                        1)
                            else:
                                state = NEC
                                stopwatch.start()
                        elif more_baking_powder_btn.collidepoint(*pos):
                            if sandbox:
                                baking_powder.more_price += baking_powder.more_level
                                baking_powder.more_level += 1
                            elif cake.amount >= baking_powder.more_price:
                                cake.amount -= baking_powder.more_price
                                baking_powder.more_price += baking_powder.more_level
                                baking_powder.more_level += 1
                            else:
                                state = NEC
                                stopwatch.start()
                    elif upgrade_page == 7:
                        if expensive_cakes_btn.collidepoint(*pos):
                            if sandbox:
                                expensive_cakes_price += 1
                                expensive_cakes_level += 2
                            elif cake.amount >= expensive_cakes_price:
                                cake.amount -= expensive_cakes_price
                                expensive_cakes_price += 1
                                expensive_cakes_level += 2
                            else:
                                state = NEC
                                stopwatch.start()
                elif state == LOAD:
                    if close_btn_alternate_rect.collidepoint(*pos):
                        state = MAIN_MENU
                    elif import_btn.collidepoint(*pos):
                        def select_file():
                            global state
                            filename = askopenfilename(filetypes=(
                                ("Cake Baker Save File", ".cbsave"),
                                ("All files", "*")
                            )
                            )
                            shutil.copyfile(filename, os.path.join(save_folder, os.path.split(filename)[-1]))
                            load(os.path.join(save_folder, os.path.split(filename)[-1]))
                            state = MAIN_MENU
                        Thread(target=select_file).start()
                    else:
                        for save_btn in saves:
                            if save_btn.collidepoint(*pos):
                                load(resource_path(os.path.join(save_folder, save_btn.filename)))
                                state = MAIN_MENU
                elif state == SAVE:
                    if close_btn_alternate_rect.collidepoint(*pos):
                        state = MAIN_MENU
                    elif new_save_btn.collidepoint(*pos):
                        title = "Type Save Name"
                        state = SAVE_INPUT
                    else:
                        for save_btn in saves:
                            if save_btn.collidepoint(*pos):
                                save(resource_path(os.path.join(save_folder, save_btn.filename)))
                                state = MAIN
                elif state == SAVE_INPUT:
                    if create_new_save_btn.collidepoint(*pos) and save_name != "":
                        save(resource_path(os.path.join(save_folder, save_name + ".cbsave")))
                        fade(MAIN_MENU)
                        state = MAIN_MENU
                    elif back_btn.collidepoint(*pos):
                        fade(MAIN_MENU)
                        state = MAIN_MENU
                elif state == SETTINGS:
                    if back_btn.collidepoint(*pos):
                        fade(MAIN_MENU)
                        state = MAIN_MENU
                    elif restart_btn.collidepoint(*pos):
                        current_save = None
                        raw_load(builtin_saves.start)
                        state = MAIN
                    elif fullscreen_btn.collidepoint(*pos):
                        if fullscreen:
                            fullscreen = False
                            window = pygame.display.set_mode((1280, 720),
                                                             flags=pygame.SCALED | pygame.RESIZABLE)
                        else:
                            fullscreen = True
                            window = pygame.display.set_mode((1280, 720),
                                                             flags=pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
                    elif fullscreen_start_btn.collidepoint(*pos):
                        fullscreen_on_start = not fullscreen_on_start
                    elif sandbox_btn.collidepoint(*pos):
                        sandbox = not sandbox
                    elif auto_save_btn.collidepoint(*pos):
                        auto_save = not auto_save
                    elif auto_load_btn.collidepoint(*pos):
                        auto_load = not auto_load
                elif state == MAIN_MENU:
                    if play_btn.collidepoint(*pos):
                        fade(MAIN)
                        state = MAIN
                    elif create_save_btn.collidepoint(*pos):
                        title = "Save Game"
                        search_saves()
                        fade(SAVE)
                        state = SAVE
                    elif load_save_btn.collidepoint(*pos):
                        title = "Select Save To Load"
                        search_saves()
                        fade(LOAD)
                        state = LOAD
                    elif settings_btn.collidepoint(*pos):
                        title = "Settings and Utilities"
                        fade(SETTINGS)
                        state = SETTINGS
                    elif exit_btn.collidepoint(*pos):
                        running = False
    if progress_bar_running:
        if percentage >= 100:
            cake.amount += 1
            progress_bar_running = False
            percentage = 0
        else:
            if oven.level > 0:
                percentage += 100 / (5 - oven.level / 10) * dt
            else:
                percentage += 20 * dt
        update_progress_bar(percentage)

    if pending_state is not None:
        state = pending_state
        pending_state = None
    if faster_oven_price_label.colliderect(upgrade_oven):
        faster_oven_price_label.left = upgrade_oven.right + 20
        faster_oven_btn.centerx = faster_oven_price_label.centerx
        faster_oven_label.centerx = faster_oven_btn.centerx
        faster_oven_max_label.center = faster_oven_btn.center
    globalstate = do_state(state)
    display.flip()
    lastglobalstate = globalstate

pygame.quit()

if auto_save and current_save is not None:
    save(current_save)

with open(config, "w") as fp:
    data = dict(fullscreen_on_start=fullscreen_on_start,
                auto_save=auto_save, auto_load=auto_load,
                current_save=current_save, volume=volume)
    fp.write(dumps(data))

sys.exit()
