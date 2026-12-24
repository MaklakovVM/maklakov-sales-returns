"""Автоматический выбор диаграммы и палитры."""
import tkinter as tk
from tkinter import ttk
from matplotlib import colormaps
import dataset
from data_scatter import Scatter, MARKER, run, NAVY

MAPS = ('viridis plasma inferno magma cividis Greys Purples Blues Greens '
        'Oranges Reds YlOrBr YlOrRd OrRd winter PuRd RdPu BuPu GnBu PuBu '
        'YlGnBu PuBuGn BuGn YlGn binary gist_yarg spring summer autumn').split()


def mode(x, y):
    if x == y:
        return 'hist' if x in dataset.numbers else 'pie'
    if x in dataset.categories:
        return 'bar'
    return 'box' if y in dataset.categories else 'scatter'


class Visual(Scatter):
    fields = dataset.fields

    def controls(self):
        tk.Label(self.top, text='Палитра', fg='white', bg=NAVY).pack(side='left', padx=6)
        self.palette = ttk.Combobox(self.top, values=MAPS, state='readonly', width=10)
        self.palette.set('YlOrRd')
        self.palette.pack(side='left', padx=4)
        self.palette.bind('<<ComboboxSelected>>', lambda e: self.redraw())

    def plot(self, ax):
        df, x, y = dataset.df, self.x, self.y
        kind = mode(x, y)
        cmap = colormaps[self.palette.get()]
        xlabel, ylabel = dataset.labels[x], dataset.labels[y]
        if kind == 'scatter':
            ax.scatter(df[x], df[y], c=df[y], cmap=cmap, marker=MARKER,
                       s=24, alpha=.72, linewidths=.2, edgecolors='#4d5361')
            ax.set(xlabel=xlabel, ylabel=ylabel)
            return 'Точечная диаграмма'
        if kind == 'hist':
            _, _, patches = ax.hist(df[x].dropna(), bins=10, edgecolor='white')
            for i, patch in enumerate(patches):
                patch.set_facecolor(cmap(.16 + i * .09))
            ax.set(xlabel=xlabel, ylabel='Число записей')
            return 'Гистограмма'
        key = y if kind == 'box' else x
        groups = df.groupby(key, sort=True, dropna=False)
        freq = groups.size()
        n = len(freq)
        names = [dataset.translations.get(k, str(k)) for k in freq.index]
        if key == 'customer':
            names = [f'Клиент {i + 1}' for i in range(n)]
        colors = [cmap(.22 + .73 * i / max(n - 1, 1)) for i in range(n)]
        if kind == 'pie':
            labels = [f'{s} · {v}' for s, v in zip(names, freq)]
            parts = ax.pie(freq, colors=colors, startangle=90, radius=.95,
                           autopct=lambda p: f'{p:.1f} %' if p >= 5 else '')
            if n <= 20:
                ax.legend(parts[0], labels, loc='center left', bbox_to_anchor=(1, .5),
                          frameon=False, fontsize=9)
            ax.set_xlabel(f'{xlabel} • {n} групп')
            return 'Круговая диаграмма'
        if kind == 'bar':
            bars = ax.bar(range(n), freq, color=colors, width=.74)
            if n <= 20:
                ax.bar_label(bars, padding=3, fontsize=9)
            ax.set(xlabel=xlabel, ylabel='Число записей')
            title = 'Столбчатая диаграмма'
        else:
            bp = ax.boxplot([part[x].dropna() for _, part in groups],
                            positions=range(n), patch_artist=True, manage_ticks=False,
                            medianprops={'color': '#122d4e', 'linewidth': 2},
                            flierprops={'markersize': 2})
            for box, color in zip(bp['boxes'], colors):
                box.set_facecolor(color)
            ax.set(xlabel=ylabel, ylabel=xlabel)
            title = 'Коробочная диаграмма'
        step = 1 if n <= 20 else (n + 9) // 10
        ax.set_xticks(range(0, n, step), names[::step],
                      rotation=45 if n > 6 else 0, ha='right' if n > 6 else 'center',
                      fontsize=9)
        return title


if __name__ == '__main__':
    run(Visual)
