"""Окно выбора признаков и базовый график."""
from datetime import datetime
import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.ticker import ScalarFormatter
from PIL import Image, ImageTk
import dataset

# Параметр варианта без персонального номера студента.
ROOT = 1
MARKER = ('^', '>', 'o', 's', 'P', 'h', '*', 'H', '<')[ROOT - 1]
NAVY, TEAL, PAPER = '#15324a', '#12695e', '#edf2f5'


class Scatter:
    fields = dataset.numbers

    def __init__(self, win):
        self.win = win
        win.title('Анализ заказов • Вариант 12')
        win.configure(bg=PAPER)
        self.x, self.y = self.fields[:2]
        self.top = tk.Frame(win, bg=NAVY, padx=10, pady=9)
        self.top.pack(fill='x')
        tk.Label(self.top, text='Заказы', font=('Arial', 15, 'bold'),
                 bg=NAVY, fg='white').pack(side='left', padx=6)
        tk.Button(self.top, text='Сохранить PNG', command=self.save,
                  bg='#caeee3', relief='flat', padx=8).pack(side='right')
        self.controls()
        area = tk.Frame(win, bg=PAPER, padx=10, pady=9)
        area.pack(fill='both', expand=True)
        area.columnconfigure(1, weight=1)
        area.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(area, width=865, height=450,
                                bg='white', highlightthickness=0)
        self.canvas.grid(row=0, column=1, sticky='nsew')
        self.buttons = {}
        for axis in ('y', 'x'):
            left = axis == 'y'
            panel = tk.Frame(area, bg=PAPER)
            panel.grid(row=int(not left), column=int(not left), sticky='nsew')
            for f in self.fields:
                b = tk.Button(panel, text=dataset.labels[f], relief='flat',
                              font=('Arial', 10), padx=4, pady=6,
                              command=lambda a=axis, k=f: self.choose(a, k))
                b.pack(side='top' if left else 'left', fill='both',
                       expand=True, padx=2, pady=2)
                self.buttons[axis, f] = b
        self.note = tk.StringVar()
        tk.Label(win, textvariable=self.note, anchor='w', bg=PAPER,
                 fg=NAVY, padx=14, pady=6).pack(fill='x')
        self.item = self.canvas.create_image(0, 0, anchor='nw')
        self.redraw()

    def controls(self):
        pass

    def choose(self, axis, name):
        setattr(self, axis, name)
        self.redraw()

    def plot(self, ax):
        ax.scatter(dataset.df[self.x], dataset.df[self.y], marker=MARKER,
                   s=24, alpha=.56, color=TEAL)
        ax.set(xlabel=dataset.labels[self.x], ylabel=dataset.labels[self.y])
        return 'Точечная диаграмма'

    def redraw(self):
        for (axis, col), b in self.buttons.items():
            active = getattr(self, axis) == col
            b.config(bg=TEAL if active else 'white', fg='white' if active else NAVY,
                     relief='sunken' if active else 'flat')
        fig = Figure(figsize=(8.65, 4.5), dpi=100, layout='constrained')
        renderer = FigureCanvasAgg(fig)
        ax = fig.subplots()
        self.kind = self.plot(ax)
        ax.set_title(self.kind, loc='left', color=NAVY, weight='bold', pad=12)
        if self.kind != 'Круговая диаграмма':
            ax.spines[['top', 'right']].set_visible(False)
            ax.set_axisbelow(True)
            ax.grid(axis='y', color='#e1e9ee')
            for axis in (ax.xaxis, ax.yaxis):
                if isinstance(axis.get_major_formatter(), ScalarFormatter):
                    axis.get_major_formatter().set_scientific(False)
        renderer.draw()
        self.image = Image.frombytes('RGBA', renderer.get_width_height(), bytes(renderer.buffer_rgba())).convert('RGB')
        self.display()
        self.note.set('Ось X — ' + dataset.labels[self.x] + '     •     Ось Y — ' +
                      dataset.labels[self.y] + f'     •     Записей {len(dataset.df)}')

    def display(self):
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.itemconfig(self.item, image=self.photo)

    def save(self):
        path = dataset.BASE / datetime.now().strftime('graph%H_%M_%S.png')
        try:
            self.image.save(path)
            self.note.set('График сохранён в ' + path.name)
            return path
        except OSError as exc:
            self.note.set('Ошибка сохранения — ' + str(exc))


def run(cls):
    win = tk.Tk()
    win.resizable(False, False)
    app = cls(win)
    win.mainloop()


if __name__ == '__main__':
    run(Scatter)
