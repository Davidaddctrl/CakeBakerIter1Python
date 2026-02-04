import tkinter as tk
from tkinter import ttk
from elevate import elevate
from ctypes import windll
from tkinter.filedialog import askdirectory
import pathlib
import os
import errno
import sys
import zipfile
import winshell
import shutil

test = False
if not test:
    elevate(False)

if windll.shell32.IsUserAnAdmin() != 0 or test:
    def resource_path(relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

    ERROR_INVALID_NAME = 123

    def is_pathname_valid(pathname: str) -> bool:
        '''
        `True` if the passed pathname is a valid pathname for the current OS;
        `False` otherwise.
        '''
        try:
            if not isinstance(pathname, str) or not pathname:
                return False
            _, pathname = os.path.splitdrive(pathname)
            root_dirname = os.environ.get('HOMEDRIVE', 'C:') \
                if sys.platform == 'win32' else os.path.sep
            assert os.path.isdir(root_dirname)
            root_dirname = root_dirname.rstrip(os.path.sep) + os.path.sep
            for pathname_part in pathname.split(os.path.sep):
                try:
                    os.lstat(root_dirname + pathname_part)
                except OSError as exc:
                    if hasattr(exc, 'winerror'):
                        if exc.winerror == ERROR_INVALID_NAME:
                            return False
                    elif exc.errno in {errno.ENAMETOOLONG, errno.ERANGE}:
                        return False
        except TypeError as exc:
            return False
        else:
            return True

    def next_clicked():
        global screen
        if screen == 0:
            label.config(text="Would you like to install or extract Cake Baker?")
            install_btn.pack(anchor="w")
            extract_btn.pack(anchor="w")
            open_btn.place_forget()
            screen = 1
        elif screen == 1:
            if selection.get() == 0:
                install_btn.pack_forget()
                extract_btn.pack_forget()
                label.config(text="Where to install Cake Baker?")
                folder_entry.place(anchor="w", x=10, rely=0.5, width=380)
                browse_btn.place(anchor="w", rely=0.5, x=390)
                path.set("C:/Program Files (x86)/Cake Baker")
                screen = 2
            if selection.get() == 1:
                install_btn.pack_forget()
                extract_btn.pack_forget()
                label.config(text="Where to extract Cake Baker?")
                folder_entry.place(anchor="w", x=10, rely=0.5, width=380)
                browse_btn.place(anchor="w", rely=0.5, x=390)
                path.set(os.path.join(pathlib.Path.home(), "downloads", "Cake Baker"))
                screen = 5
        elif screen == 2:
            if is_pathname_valid(path.get()):
                previous = ""
                for folder in os.path.split(path.get()):
                    previous = os.path.join(previous, folder)
                    if not os.path.exists(previous):
                        os.mkdir(previous)
                folder_entry.place_forget()
                browse_btn.place_forget()
                label.config(text="Create Desktop or Start Menu Shortcut")
                desktop_checkbox.pack(anchor="w")
                startmenu_checkbox.pack(anchor="w")
                screen = 3
        elif screen == 3:
            label.config(text="Installing Cake Baker")
            desktop_checkbox.pack_forget()
            startmenu_checkbox.pack_forget()
            next_btn.pack_forget()
            os.system(f"setx cakebaker \"{path.get()}\"")
            try:
                shutil.rmtree(path.get())
            except FileNotFoundError:
                pass
            with zipfile.ZipFile(resource_path("Cake Baker.zip")) as file:
                file.extractall(path.get())
            if desktop_shortcut.get():
                link_filepath = os.path.join(winshell.desktop(), "Cake Baker.lnk")
                with winshell.shortcut(link_filepath) as link:
                    link.path = os.path.join(path.get(), "Cake Baker.exe")
                    link.description = "Cake Baker"
            if startmenu_shortcut.get():
                link_filepath = os.path.join(winshell.start_menu(), "Cake Baker.lnk")
                with winshell.shortcut(link_filepath) as link:
                    link.path = os.path.join(path.get(), "Cake Baker.exe")
                    link.description = "Cake Baker"
            label.config(text="Installed Cake Baker")
            next_btn.pack(side="bottom", anchor="e", padx=10, pady=10)
            next_btn.config(text="Close")
            open_game.pack(anchor="w")
            screen = 4
        elif screen == 4:
            if open_game_var.get():
                cbpath = os.path.join(path.get(), "Cake Baker.exe").replace("/", "\\\\")
                os.system(f'start "" "{cbpath}\"')
            sys.exit()
        elif screen == 5:
            if is_pathname_valid(path.get()):
                label.config(text="Extracting Cake Baker")
                folder_entry.place_forget()
                browse_btn.place_forget()
                desktop_checkbox.pack_forget()
                startmenu_checkbox.pack_forget()
                next_btn.pack_forget()
                os.system(f"setx cakebaker \"{path.get()}\"")
                with zipfile.ZipFile(resource_path("Cake Baker.zip")) as file:
                    file.extractall(path.get())
                label.config(text="Extracted Cake Baker")
                next_btn.pack(side="bottom", anchor="e", padx=10, pady=10)
                next_btn.config(text="Close")
                open_game.pack(anchor="w")
                screen = 4

    def browse():
        folder_path = "C:/Program Files (x86)/Cake Baker"
        if selection.get() == 0:
            folder_path = askdirectory(initialdir="C:/Program Files (x86)/Cake Baker")
        elif selection.get() == 1:
            folder_path = askdirectory(initialdir=os.path.join(pathlib.Path.home(), "downloads", "Cake Baker"))
        path.set(folder_path)

    def open_game():
        cbpath = os.path.join(os.environ["cakebaker"], "Cake Baker.exe").replace("/", "\\\\")
        os.system(f'start "" "{cbpath}\"')

    screen = 0
    window = tk.Tk()
    window.title("Cake Baker Installation Wizard")
    window.iconbitmap(resource_path("icon.ico"))
    window.maxsize(480, 360)
    window.minsize(480, 360)
    window.geometry("480x360")
    label = ttk.Label(text="Welcome to the Cake Baker Installation Wizard")
    label.pack()
    next_btn = ttk.Button(text="Next", command=next_clicked)
    next_btn.pack(side="bottom", anchor="e", padx=10, pady=10)

    open_btn = ttk.Button(text="Start Game", command=open_game)
    if os.path.exists(os.environ.get("cakebaker", "NoneExistentPath")):
        open_btn.place(anchor="sw", x=10, y=350)

    selection = tk.IntVar(value=0)
    install_btn = ttk.Radiobutton(window, text="Install", variable=selection, value=0)
    extract_btn = ttk.Radiobutton(window, text="Extract", variable=selection, value=1)

    path = tk.StringVar()
    folder_entry = ttk.Entry(textvariable=path)
    browse_btn = ttk.Button(text="Browse", command=browse)

    desktop_shortcut = tk.BooleanVar(value=False)
    desktop_checkbox = ttk.Checkbutton(variable=desktop_shortcut, text="Create Desktop Shortcut")

    startmenu_shortcut = tk.BooleanVar(value=False)
    startmenu_checkbox = ttk.Checkbutton(variable=startmenu_shortcut, text="Create Start Menu Shortcut")

    open_game_var = tk.BooleanVar(value=True)
    open_game = ttk.Checkbutton(variable=open_game_var, text="Open Cake Baker after closing installer")
    window.mainloop()
