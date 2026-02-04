import pygame
from typing import Self

pygame.init()

rendered_text = {}


def render_text(text, font_to_render: pygame.font.Font, color=(255, 255, 255), underline=False, bold=False,
                italic=False) -> pygame.Surface:
    if rendered_text.get((text, font_to_render, color, underline, bold, italic)) is None:
        if font_to_render.get_underline():
            underline = False
        if font_to_render.get_bold():
            bold = False
        if font_to_render.get_italic():
            italic = False

        if underline:
            font_to_render.set_underline(True)
        if bold:
            font_to_render.set_bold(True)
        if italic:
            font_to_render.set_italic(True)
        rendered_text[(text, font_to_render, color, underline, bold, italic)] = font_to_render.render(text, True, color)
        if underline:
            font_to_render.set_underline(False)
        if bold:
            font_to_render.set_bold(False)
        if italic:
            font_to_render.set_italic(False)
    return rendered_text[(text, font_to_render, color, underline, bold, italic)]


class Image(pygame.Rect):
    def __init__(self, window: pygame.Surface, image: pygame.Surface, x, y, draw_groups: tuple = None, hidden=False):
        super().__init__(image.get_rect())
        self._image = image
        self.topleft = x, y
        self.window = window
        self.angle = 0
        self.hidden = hidden
        self.draw()
        self.__on_click = lambda: None
        if draw_groups is not None:
            for group in draw_groups:
                group.add(self)

    @property
    def image(self) -> pygame.Surface:
        return self._image

    @image.setter
    def image(self, value: pygame.Surface):
        self._image = value
        last_center = self.center
        self.size = value.get_size()
        self.center = last_center

    def flip(self, flipx, flipy, replace=True):
        new_image = pygame.transform.flip(self.image, flipx, flipy)
        if not replace:
            return new_image
        self.image = new_image

    def scale(self, size, replace=True):
        new_image = pygame.transform.scale(self.image, size)
        if not replace:
            return new_image
        self.image = new_image

    def scale_by(self, factor, replace=True):
        new_image = pygame.transform.rotozoom(self.image, 0, factor)
        if not replace:
            return new_image
        self.image = new_image

    def rotate_by(self, angle, replace=True):
        if not replace:
            return pygame.transform.rotate(self.image, angle + self.angle)
        self.angle += angle

    def rotozoom(self, angle, scale, replace=True):
        if not replace:
            return pygame.transform.rotozoom(self.image, angle + self.angle, scale)
        self.angle += angle
        self.scale_by(scale)

    def draw(self):
        self.angle %= 360
        if self.angle > 0:
            last_center = self.center
            img = pygame.transform.rotate(self.image, self.angle)
            self.size = img.get_size()
            self.center = last_center
            self.window.blit(img, self)
        else:
            self.window.blit(self.image, self)

    def _on_click(self):
        self.__on_click()

    def on_click(self, func):
        self.__on_click = func

    def do_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            if pygame.mouse.get_pressed()[0] and self.collidepoint(*pos):
                self._on_click()


class Label(Image):
    def __init__(self, window: pygame.Surface, text: pygame.Surface, x, y, draw_groups: tuple = None, hidden=False):
        super().__init__(window, text, x, y, draw_groups)

    @property
    def text(self):
        return self.image

    @text.setter
    def text(self, value):
        self.image = value

    def draw(self):
        super().draw()


class Rectangle(pygame.Rect):
    def __init__(self, window: pygame.Surface, color, x, y, width, height, border_radius=0, draw_groups: tuple = None,
                 hidden=False):
        super().__init__(x, y, width, height)
        self.window = window
        self.color = color
        self.border_radius = border_radius
        self.hidden = hidden
        if draw_groups is not None:
            for group in draw_groups:
                group.add(self)

    def draw(self):
        pygame.draw.rect(self.window, self.color, self, border_radius=self.border_radius)

    def _on_click(self):
        self.__on_click()

    def on_click(self, func):
        self.__on_click = func


class BorderedRectangle(Rectangle):
    def __init__(self, window: pygame.Surface, color, x, y, width, height, border_width, border_color=(0, 0, 0),
                 border_radius=0, draw_groups: tuple = None, hidden=False):
        super().__init__(window, border_color, x, y, width, height, border_radius)
        self.in_rect = None
        self._in_rect_color = color
        self._border_width = border_width
        self._size = self.size
        self._topleft = self.topleft
        self.create_border()
        self.hidden = hidden
        self.draw()
        if draw_groups is not None:
            for group in draw_groups:
                group.add(self)

    def create_border(self):
        self.in_rect = Rectangle(self.window, self._in_rect_color, self.x + self._border_width,
                                 self.y + self._border_width, self.width - self._border_width * 2,
                                 self.height - self._border_width * 2, self.border_radius)

    @property
    def border_width(self):
        return self._border_width

    @border_width.setter
    def border_width(self, value):
        self._border_width = value
        self.create_border()

    def draw(self):
        if self._size != self.size or self._topleft != self.topleft:
            self.create_border()
        super().draw()
        self.in_rect.draw()
        self._size = self.size
        self._topleft = self.topleft


MIDDLE = "MIDDLE"
TOP = "TOP"
BOTTOM = "BOTTOM"
LEFT = "LEFT"
RIGHT = "RIGHT"


class LabeledBorderedRectangle(BorderedRectangle):
    def __init__(self, window: pygame.Surface, label: Label, color, x, y, width, height, border_width,
                 border_color=(0, 0, 0), border_radius=0, alignmentx=MIDDLE, alignmenty=MIDDLE,
                 paddingx=5, paddingy=5, use_label_position=False, draw_groups: tuple = None, hidden=False):
        self.label = label
        super().__init__(window, color, x, y, width, height, border_width, border_color, border_radius)
        self._alignmentx = alignmentx
        self._alignmenty = alignmenty
        self._paddingx = paddingx
        self._paddingy = paddingy
        self.hidden = hidden
        assert alignmentx in (MIDDLE, LEFT, RIGHT), "alignmentx has to be MIDDLE, LEFT or RIGHT"
        assert alignmenty in (MIDDLE, TOP, BOTTOM), "alignmenty has to be MIDDLE, TOP or BOTTOM"
        self.use_label_position = use_label_position
        self.create_text()
        self.draw()
        if draw_groups is not None:
            for group in draw_groups:
                group.add(self)

    @classmethod
    def init_text_from_surface(cls, window: pygame.Surface, text: pygame.Surface, color, x, y, width, height,
                               border_width, border_color=(0, 0, 0), border_radius=0, alignmentx=MIDDLE,
                               alignmenty=MIDDLE, paddingx=5, paddingy=5, draw_groups: tuple = None, hidden=False):
        return cls(window, Label(window, text, 0, 0), color, x, y, width, height, border_width, border_color,
                   border_radius, alignmentx, alignmenty, paddingx, paddingy, draw_groups=draw_groups, hidden=hidden)

    @property
    def alignmentx(self):
        return self._alignmentx

    @alignmentx.setter
    def alignmentx(self, value):
        if value != self._alignmentx:
            self._alignmentx = value
            self.create_text()

    @property
    def alignmenty(self):
        return self._alignmenty

    @alignmenty.setter
    def alignmenty(self, value):
        if value != self._alignmenty:
            self._alignmenty = value
            self.create_text()

    @property
    def alignment(self):
        return self._alignmentx, self._alignmenty

    @alignment.setter
    def alignment(self, value):
        self.alignmentx, self.alignmenty = value

    @property
    def paddingx(self):
        return self._paddingx

    @paddingx.setter
    def paddingx(self, value):
        if value != self._paddingx:
            self._paddingx = value
            self.create_text()

    @property
    def paddingy(self):
        return self._paddingy

    @paddingy.setter
    def paddingy(self, value):
        if value != self._paddingy:
            self._paddingy = value
            self.create_text()

    @property
    def padding(self):
        return self._paddingx, self._paddingy

    @padding.setter
    def padding(self, value):
        self.paddingx, self.paddingy = value

    def create_text(self):
        assert self._alignmentx in (MIDDLE, LEFT, RIGHT), "alignmentx has to be MIDDLE, LEFT or RIGHT"
        assert self._alignmenty in (MIDDLE, TOP, BOTTOM), "alignmenty has to be MIDDLE, TOP or BOTTOM"
        if not self.use_label_position:
            if self._alignmentx == MIDDLE:
                self.label.centerx = self.in_rect.centerx
            elif self._alignmentx == LEFT:
                self.label.left = self.in_rect.left + self._paddingx
            elif self._alignmentx == RIGHT:
                self.label.right = self.in_rect.right - self._paddingx

            if self._alignmenty == MIDDLE:
                self.label.centery = self.in_rect.centery
            elif self._alignmenty == TOP:
                self.label.top = self.in_rect.top + self._paddingy
            elif self._alignmenty == BOTTOM:
                self.label.bottom = self.in_rect.bottom - self._paddingy

    def draw(self):
        if self._size != self.size or self._topleft != self.topleft:
            self.create_border()
            self.create_text()
        pygame.draw.rect(self.window, self.color, self, border_radius=self.border_radius)
        self.in_rect.draw()
        self.label.draw()
        self._size = self.size
        self._topleft = self.topleft


class DrawGroup:
    def __init__(self, items: list[Self, LabeledBorderedRectangle, BorderedRectangle, Rectangle, Label, Image] = None):
        if items is None:
            items = list()
        self.items = items

    def draw(self):
        for item in self.items:
            item.draw()

    def add(self, item):
        if not item.hidden:
            self.items.append(item)


if __name__ == "__main__":
    window = pygame.display.set_mode((1280, 720))
    running = True
    clock = pygame.time.Clock()
    font = pygame.font.Font(pygame.font.get_default_font(), 35)
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
        window.fill("blue")
        pygame.display.flip()

    pygame.quit()
