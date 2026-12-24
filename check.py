"""Проверка комплекта в графической среде. Не изменяет исходные данные."""
import re
import sys
import subprocess
import tempfile
from pathlib import Path
import tkinter as tk
from unittest.mock import patch
from PIL import Image, ImageChops
import dataset
from data_scatter import Scatter, ROOT, MARKER
from data_visual import Visual, MAPS, mode
from data_draw import Draw


def check(snap=lambda win, label: None):
    assert dataset.df.shape == (2750, 10)
    assert dataset.df.isna().sum().sum() == 0
    assert dataset.df.order_status.value_counts().tolist() == [2455, 293, 2]
    assert subprocess.check_output([sys.executable, '-c', 'import dataset, datatest'],
                                   cwd=dataset.BASE) == b''
    assert ROOT == 1 and MARKER == '^'
    assert len(set(MAPS)) == 29
    assert mode('order_status', 'product_category') == 'bar'
    print('Проверены размер, пропуски, частоты и импорт')
    w = tk.Tk()
    w.option_add('*Font', 'Arial 10')
    for cls in (Scatter, Visual, Draw):
        a = cls(w)
        w.update()
        def choose(x, y):
            a.buttons['x', x].invoke()
            a.buttons['y', y].invoke()
            w.update()
        if cls is Scatter:
            assert len(a.buttons) == 8
            assert (a.x, a.y) == ('order_quantity', 'sales')
            snap(w, 'scatter')
            choose('order_quantity', 'order_quantity')
            assert a.kind == 'Точечная диаграмма'
            snap(w, 'equal')
            print('Проверены числовые оси и совпадающие поля')
        elif cls is Visual:
            assert len(a.buttons) == 18 and a.palette.get() == 'YlOrRd'
            choose('sales', 'sales')
            assert a.kind == 'Гистограмма'
            snap(w, 'hist')
            original = a.image.copy()
            a.palette.set('winter')
            a.palette.event_generate('<<ComboboxSelected>>')
            w.update()
            assert ImageChops.difference(original, a.image).getbbox()
            snap(w, 'winter')
            choose('order_status', 'order_status')
            assert a.kind == 'Круговая диаграмма'
            snap(w, 'pie')
            choose('product_category', 'sales')
            assert a.kind == 'Столбчатая диаграмма'
            snap(w, 'bar')
            choose('order_quantity', 'product_category')
            assert a.kind == 'Коробочная диаграмма'
            snap(w, 'box')
            print('Проверены пять видов диаграмм и смена палитры')
        else:
            assert a.color == '#14563b' and a.width.get() == 5
            choose('product_category', 'sales')
            a.pen.invoke()
            assert a.active and str(a.pen['relief']) == 'sunken'
            base = a.image.copy()
            c = a.canvas
            c.event_generate('<ButtonPress-1>', x=30, y=18)
            assert ImageChops.difference(base, a.image).getbbox() == (28,16,33,21)
            c.event_generate('<ButtonRelease-1>', x=30, y=18)
            a.undo()
            assert a.image.tobytes() == base.tobytes()
            c.event_generate('<ButtonPress-1>', x=335, y=104)
            for x, y in [(337,43),(580,43),(582,105),(335,104)]:
                c.event_generate('<B1-Motion>', x=x, y=y)
            a.undo()
            assert a.image.tobytes() != base.tobytes()
            c.event_generate('<ButtonRelease-1>', x=335, y=104)
            w.update()
            snap(w, 'draw')
            with tempfile.TemporaryDirectory() as d, patch.object(dataset, 'BASE', Path(d)):
                path = a.save()
                assert re.fullmatch(r'graph\d{2}_\d{2}_\d{2}.png', path.name)
                with Image.open(path) as saved:
                    assert saved.tobytes() == a.image.tobytes()
            c.focus_force()
            w.update()
            c.event_generate('<Control-z>')
            w.update()
            assert a.image.tobytes() == base.tobytes()
            c.event_generate('<Button-3>')
            assert not a.active
            a.pen.invoke()
            a.buttons['x', 'sales'].invoke()
            assert not a.active
            print('Проверены квадрат 5 × 5, отмена, PNG и выход из режима')
        for widget in w.winfo_children():
            widget.destroy()
        w.update()
    w.destroy()
    print('Все проверки завершены')


if __name__ == '__main__':
    check()
