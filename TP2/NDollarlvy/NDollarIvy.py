import os
import pickle
import sys
import tkinter as tk
from tkinter import simpledialog
from ivy.ivy import IvyServer
from ndollar import NDollarRecognizer, Point


class NDollarApp(IvyServer):

  def __init__(self, root, canvas, status_label, dict_file="gestures.pickle"):
    IvyServer.__init__(self, "NDollarIvy")
    self.start("127.255.255.255:2010")

    self.root = root
    self.canvas = canvas
    self.status_label = status_label
    self.recognizer = NDollarRecognizer()

    self.candidate_strokes = []
    self.current_stroke = []
    self.dict_file = dict_file

    self.last_name = "Aucun"
    self.last_score = 0.0
    self.mouse_down = False
    self.last_x = None
    self.last_y = None

    self.load_templates()
    self.update_status()

    # Gestion des événements souris
    self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
    self.canvas.bind("<B1-Motion>", self.on_mouse_move)
    self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

    # Raccourcis clavier
    self.root.bind("<space>", lambda e: self.process_recognition())
    self.root.bind("<a>", lambda e: self.add_new_gesture())
    self.root.bind("<A>", lambda e: self.add_new_gesture())
    self.root.bind("<Escape>", lambda e: self.quit_app())

  def load_templates(self):
    if os.path.exists(self.dict_file):
      try:
        with open(self.dict_file, "rb") as f:
          data = pickle.load(f)
          for name, strokes in data:
            self.recognizer.add_template(name, strokes)
        print(f"{len(self.recognizer.templates)} modèles chargés.")
      except Exception as e:
        print(f"Erreur de chargement du fichier {self.dict_file} : {e}")

  def process_recognition(self):
    if len(self.candidate_strokes) > 0:
      name, score = self.recognizer.recognize(self.candidate_strokes)
      self.last_name = name
      self.last_score = score
      if score > 0.60:
        msg = f"NDollarIvy Recognized={name} Confidence={score:.2f}"
        self.send_msg(msg)
        print(f"[IVY SEND] {msg}")

      self.candidate_strokes = []
      self.canvas.delete("stroke")
      self.update_status()

  def add_new_gesture(self):
    if len(self.candidate_strokes) > 0:
      name = simpledialog.askstring(
          "Nouveau Geste", "Entrez le nom du nouveau geste :"
      )
      if name:
        data = []
        if os.path.exists(self.dict_file):
          with open(self.dict_file, "rb") as f:
            data = pickle.load(f)

        data.append((name, self.candidate_strokes))
        with open(self.dict_file, "wb") as f:
          pickle.dump(data, f)

        self.recognizer.add_template(name, self.candidate_strokes)
        self.candidate_strokes = []
        self.last_name = f"Appris: {name}"
        self.canvas.delete("stroke")
        print(f"Geste '{name}' sauvegardé dans {self.dict_file}.")
        self.update_status()

  def on_mouse_down(self, event):
    self.mouse_down = True
    self.last_x, self.last_y = event.x, event.y
    self.current_stroke = [Point(event.x, event.y)]

  def on_mouse_move(self, event):
    if self.mouse_down:
      self.current_stroke.append(Point(event.x, event.y))
      self.canvas.create_line(
          self.last_x,
          self.last_y,
          event.x,
          event.y,
          fill="red",
          width=3,
          tags=("stroke", "active_stroke"),
      )
      self.last_x, self.last_y = event.x, event.y

  def on_mouse_up(self, event):
    if self.mouse_down:
      self.mouse_down = False
      if len(self.current_stroke) > 5:
        self.candidate_strokes.append(self.current_stroke)
        self.canvas.itemconfig("active_stroke", fill="black")
        self.canvas.dtag("active_stroke")
      else:
        self.canvas.delete("active_stroke")
      self.current_stroke = []

  def update_status(self):
    self.status_label.config(
        text=f"Reconnu : {self.last_name}  (Score : {self.last_score:.2f})"
    )

  def quit_app(self):
    self.stop()
    self.root.destroy()
    sys.exit()


if __name__ == "__main__":
  root = tk.Tk()
  root.title("$N Multistroke Recognizer (Tkinter)")
  root.geometry("640x680")
  root.configure(bg="#1E1E1E")

  # Entête d'information
  info_frame = tk.Frame(root, bg="#1E1E1E")
  info_frame.pack(pady=10, fill="x")

  status_lbl = tk.Label(
      info_frame,
      text="Reconnu : Aucun  (Score : 0.00)",
      font=("Arial", 14, "bold"),
      fg="#FFFFFF",
      bg="#1E1E1E",
  )
  status_lbl.pack()

  help_lbl = tk.Label(
      info_frame,
      text="ESPACE = Reconnaître | A = Apprendre | ECHAP = Quitter",
      font=("Arial", 10),
      fg="#3498DB",
      bg="#1E1E1E",
  )
  help_lbl.pack(pady=5)

  # Zone de dessin Canvas Tkinter
  canvas = tk.Canvas(
      root,
      width=600,
      height=560,
      bg="#C8C8C8",
      highlightthickness=1,
      highlightbackground="#333333",
  )
  canvas.pack(pady=5)

  app = NDollarApp(root, canvas, status_lbl)

  root.protocol("WM_DELETE_WINDOW", app.quit_app)
  root.mainloop()