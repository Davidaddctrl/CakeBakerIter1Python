import os
import shutil

from elevate import elevate
from os.path import join, abspath
from os import mkdir, system
from tkinter.filedialog import askdirectory
import sys
from zipfile import ZipFile
import winshell
from ctypes import windll

if windll.shell32.IsUserAnAdmin() != 0:
    def resource_path(relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = abspath(".")

        return join(base_path, relative_path)


    print("Welcome to the Cake Baker Game installer")

    directory = ""

    while directory == "":
        print(r"If input is left blank C:\Program Files (x86) will be used")
        print("Type select to open a directory selection screen")
        print("Type folder where folder Cake Baker will be put")
        print("Type extract to extract portable zip file")
        directory = input("").lower()
        if directory == "":
            directory = r"C:\Program Files (x86)"
            directory_selected = True
        elif directory == "select":
            directory = askdirectory(initialdir=r"C:\Program Files (x86)", title="Select folder to put Cake Bake folder", mustexist=True)
            directory_selected = True
        elif directory == "extract":
            with ZipFile(resource_path("Cake Baker.zip")) as file:
                file.extractall("Cake Baker")
        else:
            directory_selected = True

    create_desktop_shortcut = None

    while create_desktop_shortcut is None:
        print("Create desktop shortcut [Y/N]?")
        create = input("").strip().upper()
        if create == "Y":
            create_desktop_shortcut = True
        elif create == "N":
            create_desktop_shortcut = False

    start_menu_shortcut = None

    while start_menu_shortcut is None:
        print("Create start menu shortcut [Y/N]?")
        create = input("").strip().upper()
        if create == "Y":
            start_menu_shortcut = True
        elif create == "N":
            start_menu_shortcut = False

    try:
        shutil.rmtree(join(directory, "Cake Baker", "_internal"))
    except FileNotFoundError:
        pass
    try:
        os.remove(join(directory, "Cake Baker", "Cake Baker.exe"))
    except FileNotFoundError:
        pass
    try:
        mkdir(join(directory, "Cake Baker"))
    except FileExistsError:
        pass
    with ZipFile(resource_path("Cake Baker.zip")) as file:
        file.extractall(join(directory, "Cake Baker"))

    if create_desktop_shortcut:
        link_filepath = join(winshell.desktop(), "Cake Baker.lnk")
        with winshell.shortcut(link_filepath) as link:
            link.path = join(directory, "Cake Baker", "Cake Baker.exe")
            link.description = "Cake Baker"
    if start_menu_shortcut:
        link_filepath = join(winshell.start_menu(), "Cake Baker.lnk")
        with winshell.shortcut(link_filepath) as link:
            link.path = join(directory, "Cake Baker", "Cake Baker.exe")
            link.description = "Cake Baker"
    system(f'.\\{join(directory, "Cake Baker", "Cake Baker.exe")}')
else:
    elevate()
