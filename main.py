import tkinter as tk
from interface import Application

if __name__ == "__main__":
    fenetre = tk.Tk()
    app = Application(fenetre)
    fenetre.mainloop()