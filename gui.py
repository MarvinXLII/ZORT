from pathlib import Path
from typing import ClassVar

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

import tkinter as tk
from tkinter import ttk, filedialog, Listbox
from release import RELEASE
import json
import random
import traceback
import os
import sys

sys.path.append('src')
from randomizer import Randomizer
from utility import get_filename

MAIN_TITLE = f"Octopath Traveler 0 Randomizer v{RELEASE}"

path_file = Path('previous_path.txt')
gui_json = Path('json/gui.json')

# Source: https://www.daniweb.com/programming/software-development/code/484591/a-tooltip-class-for-tkinter
class CreateToolTip(object):
    '''
    create a tooltip for a given widget
    '''
    def __init__(self, widget, text='widget info', wraplength=200, dx=25, dy=25):
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.close)
        self.wraplength = wraplength
        self.dx = dx
        self.dy = dy

    def enter(self, event=None):
        x = y = 0
        x, y, cx, cy = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + self.dx
        y += self.widget.winfo_rooty() + self.dy
        # creates a toplevel window
        self.tw = tk.Toplevel(self.widget)
        # Leaves only the label and removes the app window
        self.tw.wm_overrideredirect(True)
        self.tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(self.tw, text=self.text, justify='left',
                      background='white', relief='solid', borderwidth=1,
                      wraplength=self.wraplength,
                      font=("times", "12", "normal"),
                      padx=4, pady=6,
        )
        label.pack(ipadx=1)

    def close(self, event=None):
        self.tw.destroy()
        # if self.tw:
        #     self.tw.destroy()


@dataclass
class Node:
    label: str
    var: tk.BooleanVar
    button: tk.Button
    toggle: Callable[[], None]
    parents: List[tk.Button]
    children: List[tk.Button]

    instance_count: ClassVar[int] = 0
    def __post_init__(self):
        Node.instance_count += 1
        self._count = Node.instance_count

    def __hash__(self):
        return hash(self._count)

class GuiApplication:
    def __init__(self, settings=None, path=None):
        self.master = tk.Tk()
        self.master.geometry('750x620') # width x height
        self.master.title(MAIN_TITLE)
        self.initialize_gui()
        self.initialize_settings(settings)
        self.initialize_file_path(path)
        self.master.mainloop()

    def initialize_gui(self):

        self.warnings = []
        self.settings = {}
        self.settings['release'] = tk.StringVar()
        self.pathfile = tk.StringVar()
        self.mod = None

        with open(get_filename(gui_json), 'r') as file:
            self.json_file = json.loads(file.read())

        #####################
        # PAKS FOLDER STUFF #
        #####################

        labelfonts = ('Helvetica', 14, 'bold')
        lf = tk.LabelFrame(self.master, text='File Path', font=labelfonts)
        lf.grid(row=0, columnspan=2, sticky='nsew', padx=5, pady=5, ipadx=5, ipady=5)

        # Path to paks
        self.pathfile.set('')

        path = tk.Entry(lf, textvariable=self.pathfile, width=75, state='readonly')
        path.grid(row=0, column=0, columnspan=2, padx=(10,0), pady=3)

        path_label = tk.Label(lf)#, text='Pak file')
        path_label.grid(row=1, column=0, sticky='w', padx=5, pady=2)

        path_button = tk.Button(lf, text='Browse ...', command=self.get_path, width=20) # needs command..
        path_button.grid(row=1, column=1, sticky='e', padx=5, pady=2)
        self.build_tool_tip(path_button,
                          """
Input the path to the unpacked game.
The selected path must include "Octopath_Traveler0".
Files will be read from "Octopath_Traveler0/Content/Local/DataBase".
                          """
                          , wraplength=500)

        #####################
        # SEED & RANDOMIZER #
        #####################

        lf = tk.LabelFrame(self.master, text="Seed", font=labelfonts)
        lf.grid(row=0, column=2, columnspan=2, sticky='nsew', padx=5, pady=5, ipadx=5, ipady=5)
        self.settings['seed'] = tk.IntVar()
        self.random_seed()

        box = tk.Spinbox(lf, from_=0, to=1e8, width=9, textvariable=self.settings['seed'])
        box.grid(row=2, column=0, sticky='e', padx=60)

        seed_btn = tk.Button(lf, text='Random Seed', command=self.random_seed, width=12, height=1)
        seed_btn.grid(row=3, column=0, columnspan=1, sticky='we', padx=30, ipadx=30)

        self.randomize_btn = tk.Button(lf, text='Randomize', command=self.randomize, height=1)
        self.randomize_btn.grid(row=4, column=0, columnspan=1, sticky='we', padx=30, ipadx=30)

        ############
        # SETTINGS #
        ############

        # Tabs setup
        tab_control = ttk.Notebook(self.master)
        tabs = {name: ttk.Frame(tab_control) for name in self.json_file}
        for name, tab in tabs.items():
            tab_control.add(tab, text=name)
        tab_control.grid(row=2, column=0, columnspan=20, sticky='news')

        # options
        self.button_data = [] # (variable, button, command, children)
        self.children = {}
        self.parents = {}
        buttons = {}
        for tab_name, tab in tabs.items():
            fields = self.json_file[tab_name]
            col = 0
            for i, (key, value) in enumerate(fields.items()):
                row = i // 2
                col = i % 2
                lf = tk.LabelFrame(tab, text=key, font=labelfonts)
                lf.grid(row=row, column=col, padx=10, pady=5, ipadx=12, ipady=5, sticky='news')

                row = 0
                for s_key, stuff in value.items():
                    if 'type' in stuff and stuff['type'] == 'SpinBox':
                        self.add_box(lf, row, s_key, stuff)
                        row += 1
                    elif 'type' in stuff and stuff['type'] == 'OptionMenu':
                        self.add_options(lf, row, s_key, stuff, offset=10)
                        row += 1
                    else:
                        button = self.add_button(lf, row, 0, s_key, stuff, offset=10)
                        buttons[s_key] = button
                        if 'indent' in stuff:
                            node = self.button_data[-1]
                            for m_key, more_stuff in stuff['indent'].items():
                                if more_stuff['newline'] == 'True':
                                    row += 1
                                    offset = 30
                                elif more_stuff['newline'] == 'False':
                                    offset = 250
                                else:
                                    raise Exception("")
                                b = self.add_button(lf, row, 0, m_key, more_stuff, offset=offset, state=tk.DISABLED)
                                assert m_key not in buttons
                                buttons[m_key] = b
                                node.children.append(b)
                                self.parents[m_key].append(node.button)
                        row += 1
                        if 'depend' in stuff:
                            button.config(state=tk.DISABLED)
                            for dependency in stuff['depend']:
                                self.children[dependency].append(button)
                                self.parents[s_key].append(buttons[dependency])

        if 'Other Mods' in tabs:
            other_mods = tabs['Other Mods']
            self.patch_tab = Patches(other_mods, patches)

        # For warnings/text at the bottom
        self.canvas = tk.Canvas()
        self.canvas.grid(row=6, column=0, columnspan=20, pady=10)

    def add_button(self, frame, row, col, key, stuff, offset=0, state=tk.NORMAL):
        text = stuff['label']
        variable = tk.BooleanVar()
        command = self.make_toggler(variable, stuff)
        button = ttk.Checkbutton(frame, text=text, variable=variable, command=command, state=state)
        button.grid(row=row, column=col, padx=offset, sticky='w')
        node = Node(key, variable, button, command, [], [])
        self.button_data.append(node)
        self.build_tool_tip(node.button, stuff)
        assert key not in self.settings, key
        self.settings[key] = node.var
        assert key not in self.children, key
        self.children[key] = node.children
        assert key not in self.parents, key
        self.parents[key] = node.parents
        return button

    def add_box(self, frame, row, key, stuff):
        text = stuff['label']
        ttk.Label(frame, text=text).grid(row=row, column=0, padx=10, sticky='w')
        if 'varType' in stuff:
            if stuff['varType'] == 'double':
                variable = tk.DoubleVar()
            else:
                variable = tk.IntVar()
        else:
            variable = tk.IntVar()
        variable.set(stuff['default'])
        box = tk.Spinbox(frame, from_=stuff['min'], to=stuff['max'], increment=stuff['increment'], textvariable=variable, width=4, state='readonly')
        box.grid(row=row, column=1, sticky='w')
        assert key not in self.settings
        self.settings[key] = variable
        self.build_tool_tip(box, stuff)

    def add_options(self, frame, row, key, stuff, offset=0):
        text = stuff['label']
        ttk.Label(frame, text=text).grid(row=row, column=0, padx=offset, sticky='w')
        options = stuff['options']
        variable = tk.StringVar()
        assert stuff['default'] in options
        variable.set(stuff['default'])
        box = tk.OptionMenu(frame, variable, *stuff['options'])
        box.config(width=10)
        box.grid(row=row, column=1, sticky='e')
        assert key not in self.settings
        self.settings[key] = variable
        self.build_tool_tip(box, stuff)

    def get_button_data(self, variable=None, button=None, command=None):
        for node in self.button_data:
            if variable and variable == node.var:
                break
            if button and button == node.button:
                break
            if command and command == node.command:
                break
        else:
            sys.exit("Variable not stored in button_data!")
        return node

    def make_toggler(self, variable, stuff):
        def f():
            node = self.get_button_data(variable)

            if node.var.get():
                # Current button is enabled, so toggle on children only
                children = deque(node.children)
                while children:
                    child = children.popleft()
                    nc = self.get_button_data(button=child)
                    nc.button.config(state=tk.NORMAL)
                    if nc.var.get():
                        children += nc.children
            else:
                # Disable this node if all normal parents are off
                # Skip disabling root nodes
                for parent in node.parents:
                    np = self.get_button_data(button=parent)
                    if np.var.get() and np.button['state'].string == 'normal':
                        break
                else:
                    if node.parents:
                        node.button.config(state=tk.DISABLED)

                # Only disable if all parents are disabled.
                # If current button is disabled, must disable all descendents
                children = deque(node.children)
                while children:
                    child = children.popleft()
                    nc = self.get_button_data(button=child)
                    for parent in nc.parents:
                        np = self.get_button_data(button=parent)
                        if np.var.get() and np.button.cget('state').string == 'normal':
                            break
                    else:
                        nc.button.config(state=tk.DISABLED)
                        children += nc.children

        return f

    def get_path(self):
        path = filedialog.askdirectory(title="Select a folder")
        self.initialize_file_path(path)

    def initialize_file_path(self, path):
        if path:
            path = Path(path)
            while path.name != 'Octopath_Traveler0':
                path = path.parent
                if path == path.parent:
                    self.clear_bottom_labels()
                    self.bottom_label('Path must contain Octopath_Traveler0', 'red', 0)
                    return
            child = path.joinpath('Content/Local/DataBase')
            if not child.is_relative_to(path):
                self.clear_bottom_labels()
                self.bottom_label('Path must contain Octopath_Traveler0/Content/Local/DataBase', 'red', 0)
                return

            self.clear_bottom_labels()
            self.pathfile.set(str(path))

            with open(path_file, 'w') as file:
                file.write(str(path))

    def build_tool_tip(self, button, field, wraplength=200):
        if isinstance(field, str):
            CreateToolTip(button, field, wraplength, dx=25, dy=35)
        if isinstance(field, dict):
            if 'help' in field:
                CreateToolTip(button, field['help'].encode('utf-8'))

    def initialize_settings(self, settings):
        self.settings['release'].set(RELEASE)
        if settings is None:
            return

        for key, value in settings.items():
            if key == 'release':
                continue
            if key not in self.settings:
                continue
            self.settings[key].set(value)

        queue = set(filter(lambda x: not x.parents, self.button_data))
        while queue:
            next_queue = set()
            for node in queue:
                node.button.config(state=tk.NORMAL)
                if node.var.get():
                    next_queue.update([self.get_button_data(button=c) for c in node.children])
            queue = next_queue

    def bottom_label(self, text, fg, row):
        L = tk.Label(self.canvas, text=text, fg=fg)
        L.grid(row=row, columnspan=20)
        self.warnings.append(L)
        self.master.update()

    def clear_bottom_labels(self):
        while self.warnings != []:
            warning = self.warnings.pop()
            warning.destroy()
        self.master.update()

    def random_seed(self):
        self.settings['seed'].set(random_seed())

    def randomize(self):
        if self.pathfile.get() == '':
            self.clear_bottom_labels()
            self.bottom_label('Must select a path to unpacked game files.', 'red', 0)
            return

        settings = { key: value.get() for key, value in self.settings.items() }

        self.clear_bottom_labels()
        self.bottom_label('Randomizing....', 'blue', 0)

        if randomize(settings, Path(self.pathfile.get())):
            self.clear_bottom_labels()
            self.bottom_label('Randomizing...done! Good luck!', 'blue', 0)
        else:
            self.clear_bottom_labels()
            self.bottom_label('Randomizing failed.', 'red', 0)


def randomize(settings, path):
    print('Randomizing with seed', settings['seed'])
    settings['release'] = RELEASE
    with open('settings.json', 'w') as file:
        json.dump(settings, file, indent=4)

    try:
        mod = Randomizer()
        mod.initialize(settings, path)
        mod.randomize()
        mod.miscellaneous(settings)
        mod.dump()
        return True
    except:
        traceback.print_exc()
        print('Failed with seed', settings['seed'])
        return False


def random_seed():
    return random.randint(0, 99999999)


def load_path_file():
    if path_file.exists():
        with open(path_file, 'r') as file:
            path = Path(file.readline().rstrip('\n').rstrip('\r'))
        return path
    return None


if __name__ == '__main__':
    exe_path = Path(sys.argv[0]).parent
    if exe_path:
        os.chdir(exe_path)

    settings_file = None
    if len(sys.argv) > 2:
        print('Usage: python gui.py <settings.json>')
    elif len(sys.argv) == 2:
        settings_file = Path(sys.argv[1])
    else:
        if os.path.isfile('settings.json'):
            settings_file = Path('settings.json')

    path = load_path_file()

    settings = None
    if settings_file:
        with open(settings_file, 'r') as file:
            settings = json.load(file)

    GuiApplication(settings, path)
