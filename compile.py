import os
import shutil


command = r'pyinstaller --noconfirm --onedir --windowed  --icon "D:/PycharmProjects/CakeBakerOld/icon.ico" ' \
          r'--add-data "D:/PycharmProjects/CakeBakerOld/assets;assets/"  --add-data ' \
          r'"D:/PycharmProjects/CakeBakerOld/icon.ico;."' \
          r'  "D:/PycharmProjects/CakeBakerOld/main.py"'

os.system(command)
try:
    os.rename("dist/main/main.exe", "dist/main/Cake Baker.exe")
except FileNotFoundError:
    pass
try:
    os.remove("Cake Baker.zip")
except FileNotFoundError:
    pass
try:
    os.remove("installer/Cake Baker.zip")
except FileNotFoundError:
    pass
shutil.make_archive("Cake Baker", "zip", "dist/main")
shutil.make_archive("installer/Cake Baker", "zip", "dist/main")

os.chdir(os.path.join(os.getcwd(), "installer"))

command = r'pyinstaller --noconfirm --onefile --console --add-data ' \
          r'"D:/PycharmProjects/CakeBakerOld/installer/Cake Baker.zip;."' \
          r'  "D:/PycharmProjects/CakeBakerOld/installer/installerv2.pyw" --icon ' \
          r'"D:\PycharmProjects\CakeBakerPyGame\icon.ico"' \
          r' --add-data "D:\PycharmProjects\CakeBakerPyGame\installer\icon.ico;."'

os.system(command)
try:
    os.remove("dist/Cake Baker Installer Wizard.exe")
except FileNotFoundError:
    pass
try:
    os.rename("dist/installerv2.exe", "dist/Cake Baker Installer Wizard Beta 0.5.3.exe")
except FileNotFoundError:
    pass