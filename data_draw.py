"""Рисование поверх диаграммы с одноуровневой отменой."""
import tkinter as tk
from tkinter import colorchooser
from PIL import ImageDraw
from data_scatter import ROOT, NAVY, run
from data_visual import Visual


class Draw(Visual):
    def controls(self):
        super().controls()
        self.active = False
        self.last = self.before = None
        self.color = '#14563b'
        self.width = tk.IntVar(value=ROOT // 2 + 5)
        self.pen = tk.Button(self.top, text='Карандаш', command=self.toggle)
        self.pen.pack(side='left', padx=8)
        self.swatch = tk.Button(self.top, bg=self.color, width=2, command=self.pick)
        self.swatch.pack(side='left')
        tk.Label(self.top, text='Толщина', bg=NAVY, fg='white').pack(side='left', padx=6)
        tk.Spinbox(self.top, from_=1, to=60, width=3, state='readonly',
                   textvariable=self.width).pack(side='left')
        tk.Button(self.top, text='Отмена', command=self.undo).pack(side='left', padx=6)
        self.win.bind('<Control-z>', self.undo)
        self.win.bind('<Control-Z>', self.undo)
        self.win.bind('<Button-3>', lambda e: self.reset())
        self.win.bind('<ButtonRelease-1>', self.end)

    def __init__(self, win):
        super().__init__(win)
        self.canvas.bind('<ButtonPress-1>', self.start)
        self.canvas.bind('<B1-Motion>', self.move)

    def pick(self):
        _, color = colorchooser.askcolor(self.color, parent=self.win, title='Цвет кисти')
        if color:
            self.color = color
            self.swatch.config(bg=color)

    def toggle(self):
        if self.active:
            self.reset()
        else:
            self.active = True
            self.pen.config(relief='sunken', bg='#b9eedc')
            try:
                self.canvas.config(cursor='pencil')
            except tk.TclError:
                self.canvas.config(cursor='crosshair')

    def reset(self):
        self.active = False
        self.last = None
        self.pen.config(relief='raised', bg=self.win.cget('bg'))
        self.canvas.config(cursor='')

    def redraw(self):
        self.reset()
        self.before = None
        super().redraw()

    def start(self, event):
        if self.active:
            self.before = self.image.copy()
            self.last = (event.x, event.y)
            self.move(event)

    def move(self, event):
        if self.last is None:
            return
        draw = ImageDraw.Draw(self.image)
        size = self.width.get()
        x, y = event.x, event.y
        if self.last != (x, y):
            draw.line([self.last, (x, y)], fill=self.color, width=size)
        a, b = x - size // 2, y - size // 2
        draw.rectangle((a, b, a + size - 1, b + size - 1), fill=self.color)
        self.last = (x, y)
        self.display()

    def end(self, event):
        self.last = None

    def undo(self, event=None):
        if self.last is None and self.before is not None:
            self.image, self.before = self.before, None
            self.display()


if __name__ == '__main__':
    run(Draw)
