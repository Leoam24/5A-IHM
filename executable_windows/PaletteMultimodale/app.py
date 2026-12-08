import os
import pickle
import sys
import time
import math
import re
import tkinter as tk

import socket
import unicodedata

# --- FIX UNICODE DECODE ERROR POUR SRA5 / IVY ---
class SafeBytes(bytes):
    def decode(self, encoding='utf-8', errors='strict'):
        try:
            return super().decode(encoding, errors)
        except UnicodeDecodeError:
            # Fallback vers latin-1 pour gérer les accents Windows CP1252 sans erreur
            return super().decode('latin-1', errors='replace')

_orig_recv = socket.socket.recv
def _safe_recv(self, bufsize, flags=0):
    data = _orig_recv(self, bufsize, flags)
    return SafeBytes(data)

socket.socket.recv = _safe_recv
# ------------------------------------------------

from ivy.std_api import IvyInit, IvyStart, IvyStop, IvyBindMsg, IvySendMsg
from ndollar import NDollarRecognizer, Point

TIMEOUT_MS = 10000  # Expiration du délai de fusion (5 secondes)

COULEURS_MAP = {
    "rouge": "#E74C3C",
    "vert": "#2ECC71",
    "bleu": "#3498DB",
    "orange": "#E67E22",
    "jaune": "#F1C40F",
    "violet": "#8E44AD",
    "rose": "#E84393",
    "noir": "#17202A",
    "blanc": "#F8F9F9",
    "gris": "#7F8C8D",
    "marron": "#8E5B3A",
    "turquoise": "#1ABC9C",
    "defaut": "#95A5A6"
}

# ==========================================
# 1. MOTEUR DE FUSION MULTIMODALE (FSM)
# ==========================================
class FusionEngine:
    def __init__(self):
        self.reset()

    def reset(self):
        self.etat = "S0"          # Repos
        self.action = None        # CREER, DEPLACER, SUPPRIMER
        self.forme = None         # rectangle, cercle, triangle, losange
        self.couleur = "defaut"
        self.target_id = None     # ID de la forme sélectionnée
        self.pos_x = None
        self.pos_y = None
        self.timestamp = 0

    def start_timer(self):
        if self.timestamp == 0:
            self.timestamp = time.time() * 1000

    def verifier_et_executer(self, force_timeout=False):
        # --- ACTION : CREER ---
        if self.etat == "S7" or (force_timeout and self.action == "CREER" and self.forme):
            x = self.pos_x if self.pos_x is not None else 250
            y = self.pos_y if self.pos_y is not None else 120
            
            msg = f"Palette:CreerForme {self.forme} {x} {y} {self.couleur}"
            IvySendMsg(msg)
            print(f"\n[FUSION REUSSIE - CREER] -> {msg}")
            
            creer_forme_visuelle(self.forme, x, y, self.couleur)
            self.reset()

        # --- ACTION : DEPLACER ---
        elif self.etat == "S10" or (force_timeout and self.action == "DEPLACER" and self.pos_x is not None):
            if self.target_id is not None:
                msg = f"Palette:DeplacerForme id={self.target_id} x={self.pos_x} y={self.pos_y}"
                deplacer_forme_visuelle(self.target_id, self.pos_x, self.pos_y)
            else:
                msg = f"Palette:Deplacer {self.pos_x} {self.pos_y}"
            IvySendMsg(msg)
            print(f"\n[FUSION REUSSIE - DEPLACER] -> {msg}")
            self.reset()

        # --- ACTION : SUPPRIMER ---
        elif self.etat == "S3" and (force_timeout or self.target_id is not None):
            if self.target_id is not None:
                msg = f"Palette:SupprimerForme id={self.target_id}"
                canvas_palette.delete(f"shape_{self.target_id}")
            else:
                msg = "Palette:Supprimer"
            IvySendMsg(msg)
            print(f"\n[FUSION REUSSIE - SUPPRIMER] -> {msg}")
            self.reset()

fusion = FusionEngine()

# ==========================================
# 2. RECONNAISSEUR DE GESTES N-DOLLAR (TKINTER)
# ==========================================
class GestureCanvasManager:
    def __init__(self, canvas_widget, dict_file="gestures.pickle"):
        self.canvas = canvas_widget
        self.recognizer = NDollarRecognizer()
        self.candidate_strokes = []
        self.current_stroke = []
        self.dict_file = dict_file
        self.timer_id = None
        self.load_templates()

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def load_templates(self):
        if os.path.exists(self.dict_file):
            try:
                with open(self.dict_file, 'rb') as f:
                    data = pickle.load(f)
                    for name, strokes in data:
                        self.recognizer.add_template(name, strokes)
                print(f"[NDollar] {len(self.recognizer.templates)} modèles chargés.")
            except Exception as e:
                print(f"[NDollar] Erreur lecture pickle : {e}")
        
        if len(self.recognizer.templates) == 0:
            self.generate_default_templates()

    def generate_default_templates(self):
        default_data = []
        cercle_pts = [Point(100 + 50*math.cos(2*math.pi*i/35), 100 + 50*math.sin(2*math.pi*i/35)) for i in range(36)]
        default_data.append(("cercle", [cercle_pts]))

        def make_shape(corners):
            pts = []
            for i in range(len(corners)-1):
                x1, y1 = corners[i]
                x2, y2 = corners[i+1]
                for t in range(10):
                    pts.append(Point(x1 + (x2-x1)*(t/10.0), y1 + (y2-y1)*(t/10.0)))
            pts.append(Point(corners[-1][0], corners[-1][1]))
            return [pts]

        default_data.append(("rectangle", make_shape([(50,50), (150,50), (150,150), (50,150), (50,50)])))
        default_data.append(("triangle", make_shape([(100,40), (160,150), (40,150), (100,40)])))
        default_data.append(("losange", make_shape([(100,40), (160,100), (100,160), (40,100), (100,40)])))

        for name, strokes in default_data:
            self.recognizer.add_template(name, strokes)

        try:
            with open(self.dict_file, 'wb') as f:
                pickle.dump(default_data, f)
            print(f"[NDollar] 4 formes générées par défaut dans {self.dict_file}.")
        except Exception as e:
            print(f"[NDollar] Erreur sauvegarde : {e}")

    def on_press(self, event):
        self.current_stroke = [Point(event.x, event.y)]
        self.last_x, self.last_y = event.x, event.y

    def on_drag(self, event):
        if self.current_stroke:
            self.current_stroke.append(Point(event.x, event.y))
            self.canvas.create_line(self.last_x, self.last_y, event.x, event.y, fill="#E74C3C", width=3, tags="stroke")
            self.last_x, self.last_y = event.x, event.y

    def on_release(self, event):
        if len(self.current_stroke) > 5:
            self.candidate_strokes.append(self.current_stroke)
            self.current_stroke = []

            if self.timer_id:
                root.after_cancel(self.timer_id)
            self.timer_id = root.after(500, self.reconnaître_geste)

    def reconnaître_geste(self):
        if not self.candidate_strokes:
            return

        strokes = self.candidate_strokes
        self.candidate_strokes = []

        name, score = self.recognizer.recognize(strokes)
        print(f"[NDollar Canvas] Geste reconnu : {name} (Score : {score:.2f})")

        if score > 0.40:
            IvySendMsg(f"NDollarIvy Recognized={name} Confidence={score:.2f}")
            on_geste("NDollarCanvas", name)
        else:
            lbl_geste_info.config(text=f"Dernier geste : Non reconnu ({score:.2f})", fg="#E74C3C")

        self.canvas.delete("stroke")

# ==========================================
# 3. DESSIN VISUEL SUR PALETTE TKINTER
# ==========================================
compteur_id = 1

def creer_forme_visuelle(type_forme, x, y, couleur_nom):
    global compteur_id
    c_hex = COULEURS_MAP.get(couleur_nom, COULEURS_MAP["defaut"])
    r = 25
    item_id = compteur_id
    compteur_id += 1

    tag_obj = f"shape_{item_id}"

    if type_forme in ["cercle", "rond", "ellipse"]:
        canvas_palette.create_oval(x-r, y-r, x+r, y+r, fill=c_hex, outline="white", width=2, tags=tag_obj)
    elif type_forme == "rectangle":
        canvas_palette.create_rectangle(x-r, y-r, x+r, y+r, fill=c_hex, outline="white", width=2, tags=tag_obj)
    elif type_forme == "triangle":
        canvas_palette.create_polygon(x, y-r, x-r, y+r, x+r, y+r, fill=c_hex, outline="white", width=2, tags=tag_obj)
    elif type_forme == "losange":
        canvas_palette.create_polygon(x, y-r, x+r, y, x, y+r, x-r, y, fill=c_hex, outline="white", width=2, tags=tag_obj)
    else:
        canvas_palette.create_oval(x-r, y-r, x+r, y+r, fill=c_hex, outline="white", width=2, tags=tag_obj)

    canvas_palette.create_text(x, y, text=str(item_id), fill="white", font=("Arial", 10, "bold"), tags=tag_obj)

def deplacer_forme_visuelle(item_id, new_x, new_y):
    try:
        tag_obj = f"shape_{item_id}"
        items = canvas_palette.find_withtag(tag_obj)
        if items:
            coords = canvas_palette.coords(items[0])
            if len(coords) == 4:
                old_x = (coords[0] + coords[2]) / 2
                old_y = (coords[1] + coords[3]) / 2
            else:
                old_x, old_y = coords[0], coords[1]
                
            dx = new_x - old_x
            dy = new_y - old_y
            canvas_palette.move(tag_obj, dx, dy)
    except Exception as e:
        print(f"Erreur déplacement visuel : {e}")

# ==========================================
def normaliser_texte(texte):
    """ Supprime les accents et met en minuscules """
    nfkd = unicodedata.normalize('NFD', texte.lower())
    return "".join([c for c in nfkd if not unicodedata.combining(c)])

def on_parole(agent, *args):
    if not args or not args[0].strip():
        return

    texte_brut = args[0]
    texte = normaliser_texte(texte_brut)
    mots = set(re.findall(r"[a-z]+", texte))
    print(f"[DEBUG SRA5 REÇU] '{texte}'")

    action_trouvee = False

    # 1. DÉTECTION DE L'ACTION
    if mots.intersection({
        "supprimer", "supprime", "supprimes", "supprimez",
        "effacer", "efface", "effaces", "effacez",
        "enlever", "enleve", "enleves", "enlevez",
        "retirer", "retire", "retires", "retirez",
    }):
        fusion.action = "SUPPRIMER"
        fusion.etat = "S3"
        action_trouvee = True
        lbl_parole_info.config(text="Parole SRA5 : \"supprimer\"", fg="#9B59B6")

    elif mots.intersection({
        "creer", "cree", "crees", "creez", "creons",
        "dessiner", "dessine", "dessines", "dessinez", "dessinons",
        "ajouter", "ajoute", "ajoutes", "ajoutez", "ajoutons",
        "faire", "fais", "fait", "faites", "faisons",
    }):
        fusion.action = "CREER"
        if fusion.etat == "S0":
            fusion.etat = "S2"
        action_trouvee = True
        lbl_parole_info.config(text="Parole SRA5 : \"creer\"", fg="#9B59B6")

    elif mots.intersection({
        "deplacer", "deplace", "deplaces", "deplacez", "deplacons",
        "bouger", "bouge", "bouges", "bougez", "bougeons",
        "mettre", "mets", "met", "mettez", "mettons",
        "placer", "place", "places", "placez",
        "poser", "pose", "poses", "posez",
    }):
        fusion.action = "DEPLACER"
        if fusion.etat == "S0":
            fusion.etat = "S1"
        elif fusion.etat == "S9":
            fusion.etat = "S10"
        action_trouvee = True
        lbl_parole_info.config(text="Parole SRA5 : \"deplacer\"", fg="#9B59B6")

    # 2. DÉTECTION DE LA COULEUR
    couleur = next((c for c, variantes in (
        ("rouge", {"rouge", "rouges"}),
        ("vert", {"vert", "verte", "verts", "vertes"}),
        ("bleu", {"bleu", "bleue", "bleus", "bleues"}),
        ("orange", {"orange", "oranges"}),
        ("jaune", {"jaune", "jaunes"}),
        ("violet", {"violet", "violets", "violette", "violettes"}),
        ("rose", {"rose", "roses"}),
        ("noir", {"noir", "noirs", "noire", "noires"}),
        ("blanc", {"blanc", "blancs", "blanche", "blanches"}),
        ("gris", {"gris", "grise", "grises"}),
        ("marron", {"marron", "marrons"}),
        ("turquoise", {"turquoise", "turquoises"}),
    ) if mots.intersection(variantes)), None)
    if couleur is None and (
        "defaut" in mots
        or ("cette" in mots and "couleur" in mots)
        or ("couleur" in mots and "habituelle" in mots)
    ):
        couleur = "defaut"

    couleur_trouvee = couleur is not None
    if couleur_trouvee:
        fusion.couleur = couleur
        if fusion.etat == "S2":
            fusion.etat = "S5"
        elif fusion.etat == "S4":
            fusion.etat = "S6"

    # Lancement du timer seulement si une action/couleur valide est reconnue
    if action_trouvee or couleur_trouvee:
        fusion.start_timer()
        fusion.verifier_et_executer()

def on_geste(agent, *args):
    forme = args[0].lower().strip()
    print(f"[Modalité Geste] Forme reçue : {forme}")
    lbl_geste_info.config(text=f"Dernier geste reconnu : {forme}", fg="#2ECC71")
    fusion.start_timer()

    fusion.forme = "cercle" if forme in ["rond", "ellipse"] else forme

    # Si l'action est déjà fixée sur DEPLACER, le geste n'écrase pas l'action
    if fusion.action != "DEPLACER":
        if fusion.etat in ["S0", "S2"]:
            fusion.etat = "S4"
        elif fusion.etat == "S5":
            fusion.etat = "S6"

    fusion.verifier_et_executer()

def on_clic_pos(agent, *args):
    x, y = int(args[0]), int(args[1])
    print(f"[Modalité Pointage] Clic Pos X:{x} Y:{y}")
    fusion.start_timer()

    fusion.pos_x, fusion.pos_y = x, y
    
    # Validation selon l'action en cours
    if fusion.action == "CREER" or fusion.etat in ["S4", "S5", "S6"]:
        fusion.etat = "S7"
    elif fusion.action == "DEPLACER" or fusion.etat == "S1":
        if fusion.target_id is not None:
            fusion.etat = "S10"
        else:
            fusion.etat = "S9"
    elif fusion.etat == "S8":
        fusion.etat = "S10"

    fusion.verifier_et_executer()

def on_clic_select(agent, *args):
    target_id = int(args[0])
    print(f"[Modalité Pointage] Clic Sélection ID:{target_id}")
    fusion.start_timer()

    fusion.target_id = target_id
    if fusion.action == "DEPLACER" or fusion.etat == "S1":
        if fusion.pos_x is not None:
            fusion.etat = "S10"
        else:
            fusion.etat = "S8"
    elif fusion.etat == "S9":
        fusion.etat = "S10"
    elif fusion.action == "SUPPRIMER" or fusion.etat == "S3":
        fusion.etat = "S3"

    fusion.verifier_et_executer()

def gerer_clic_palette(event):
    clicked = canvas_palette.find_withtag("current")
    if clicked:
        tags = canvas_palette.gettags(clicked[0])
        for tag in tags:
            if tag.startswith("shape_"):
                obj_id = int(tag.split("_")[1])
                on_clic_select(None, obj_id)
                return
    on_clic_pos(None, event.x, event.y)

# ==========================================
# 5. INTERFACE TKINTER PRINCIPALE
# ==========================================
root = tk.Tk()
root.title("Palette Multimodale - Moteur de Fusion & Vocal")
root.geometry("540x750")
root.configure(bg="#1E1E1E")

# 1. PALETTE DE DESSIN
lbl_palette_title = tk.Label(root, text="PALETTE D'AFFICHAGE (Clic pour positionner / sélectionner ID)", font=("Arial", 9, "bold"), fg="#3498DB", bg="#1E1E1E")
lbl_palette_title.pack(pady=(5, 2))

canvas_palette = tk.Canvas(root, width=500, height=220, bg="#2C3E50", highlightthickness=1, highlightbackground="#34495E")
canvas_palette.pack(pady=2)
canvas_palette.bind("<Button-1>", gerer_clic_palette)

# 2. RECONNAISSEUR DE GESTES
lbl_geste_title = tk.Label(root, text="ZONE DE DESSIN N-DOLLAR (Tracer la forme ci-dessous)", font=("Arial", 9, "bold"), fg="#E74C3C", bg="#1E1E1E")
lbl_geste_title.pack(pady=(8, 2))

canvas_geste = tk.Canvas(root, width=500, height=130, bg="#111827", highlightthickness=1, highlightbackground="#E74C3C")
canvas_geste.pack(pady=2)

lbl_geste_info = tk.Label(root, text="Geste : En attente d'un tracé...", font=("Arial", 9, "italic"), fg="#95A5A6", bg="#1E1E1E")
lbl_geste_info.pack(pady=1)

lbl_parole_info = tk.Label(root, text="Parole SRA5 : En attente d'une commande vocale...", font=("Arial", 9, "bold"), fg="#9B59B6", bg="#1E1E1E")
lbl_parole_info.pack(pady=1)

gesture_manager = GestureCanvasManager(canvas_geste)

# 3. TABLEAU DE BORD FSM
frame_info = tk.Frame(root, bg="#1E1E1E")
frame_info.pack(pady=5)

lbl_etat = tk.Label(frame_info, text="", font=("Arial", 10), bg="#1E1E1E", anchor="w")
lbl_etat.pack(fill="x")
lbl_action = tk.Label(frame_info, text="", font=("Arial", 10), bg="#1E1E1E", anchor="w")
lbl_action.pack(fill="x")
lbl_forme = tk.Label(frame_info, text="", font=("Arial", 10), bg="#1E1E1E", anchor="w")
lbl_forme.pack(fill="x")
lbl_couleur = tk.Label(frame_info, text="", font=("Arial", 10), bg="#1E1E1E", anchor="w")
lbl_couleur.pack(fill="x")
lbl_target = tk.Label(frame_info, text="", font=("Arial", 10), bg="#1E1E1E", anchor="w")
lbl_target.pack(fill="x")
lbl_pos = tk.Label(frame_info, text="", font=("Arial", 10), bg="#1E1E1E", anchor="w")
lbl_pos.pack(fill="x")

lbl_timer = tk.Label(root, text="", font=("Arial", 10, "bold"), fg="#E6961E", bg="#1E1E1E")
lbl_timer.pack(pady=5)

# --- Initialisation Ivy ---
IvyInit("PaletteMultimodaleComplete", "Prêt", 0)
IvyStart("127.255.255.255:2010")

IvyBindMsg(on_parole, r"^sra5 (.*)")
IvyBindMsg(on_geste, r"^(?:NDollarIvy Recognized=|1_Recognizer gesture=)(\w+)")
IvyBindMsg(on_clic_pos, r"^Palette Clic x=(\d+) y=(\d+)")
IvyBindMsg(on_clic_select, r"^Palette Select id=(\d+)")

def update_gui():
    lbl_etat.config(text=f"ÉTAT COURANT : {fusion.etat}", fg="#32CD32" if fusion.etat != "S0" else "#C83232")
    lbl_action.config(text=f"ACTION : {fusion.action}", fg="#32CD32" if fusion.action else "#C83232")
    lbl_forme.config(text=f"FORME : {fusion.forme}", fg="#32CD32" if fusion.forme else "#C83232")
    
    col_color = "#FFFFFF" if fusion.couleur == "defaut" else "#32CD32"
    lbl_couleur.config(text=f"COULEUR : {fusion.couleur}", fg=col_color)
    
    lbl_target.config(text=f"TARGET ID : {fusion.target_id}", fg="#32CD32" if fusion.target_id is not None else "#C83232")
    
    pos_str = f"{fusion.pos_x}, {fusion.pos_y}" if fusion.pos_x is not None else "None"
    lbl_pos.config(text=f"POS X, Y : {pos_str}", fg="#32CD32" if fusion.pos_x is not None else "#C83232")

    maintenant = time.time() * 1000
    if fusion.timestamp > 0:
        ecoule = maintenant - fusion.timestamp
        restant = max(0, int(TIMEOUT_MS - ecoule))
        lbl_timer.config(text=f"Timeout (Time) : {restant} ms")

        if ecoule > TIMEOUT_MS:
            print(f"[TIMEOUT] Expiration du délai dans l'état {fusion.etat}.")
            fusion.verifier_et_executer(force_timeout=True)
            fusion.reset()
    else:
        lbl_timer.config(text="")

    root.after(50, update_gui)

def on_closing():
    IvyStop()
    root.destroy()
    sys.exit()

root.protocol("WM_DELETE_WINDOW", on_closing)
update_gui()
root.mainloop()