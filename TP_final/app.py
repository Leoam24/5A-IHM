import sys
import re
import pygame
from ivy.std_api import IvyInit, IvyStart, IvyStop, IvyBindMsg, IvySendMsg

# --- Configuration graphique du Moteur de Fusion ---
LARGEUR, HAUTEUR = 550, 400
BLANC = (255, 255, 255)
NOIR = (30, 30, 30)
ROUGE = (200, 50, 50)
VERT = (50, 200, 50)
ORANGE = (230, 150, 30)
BLEU = (60, 140, 230)

TIMEOUT_MS = 2500

# --- Structure de Gestion du Contexte et de la Machine à États ---
class FusionEngine:
    def __init__(self):
        self.reset()

    def reset(self):
        self.etat = "S0"          # Repos
        self.action = None        # CREER, DEPLACER, SUPPRIMER
        self.forme = None         # rectangle, cercle, triangle, losange
        self.couleur = "defaut"   # rouge, vert, bleu, defaut
        self.target_id = None     # Identifiant de la forme sélectionnée
        self.pos_x = None
        self.pos_y = None
        self.timestamp = 0

    def start_timer(self):
        if self.timestamp == 0:
            self.timestamp = pygame.time.get_ticks()

    def verifier_et_executer(self, force_timeout=False):
        # S7 : Objet fini -> Création
        if self.etat == "S7" or (force_timeout and self.action == "CREER" and self.forme):
            x = self.pos_x if self.pos_x is not None else 250
            y = self.pos_y if self.pos_y is not None else 250
            msg = f"Palette:CreerForme {self.forme} {x} {y} {self.couleur}"
            IvySendMsg(msg)
            print(f"\n[FUSION REUSSIE - CREER] -> {msg}")
            self.reset()

        # S10 : État intermédiaire déplacement -> Déplacement
        elif self.etat == "S10" or (force_timeout and self.action == "DEPLACER" and self.pos_x is not None):
            if self.target_id is not None:
                msg = f"Palette:DeplacerForme id={self.target_id} x={self.pos_x} y={self.pos_y}"
            else:
                msg = f"Palette:Deplacer {self.pos_x} {self.pos_y}"
            IvySendMsg(msg)
            print(f"\n[FUSION REUSSIE - DEPLACER] -> {msg}")
            self.reset()

        # S3 : Mode supprimer -> Suppression
        elif self.etat == "S3" and (force_timeout or self.target_id is not None):
            if self.target_id is not None:
                msg = f"Palette:SupprimerForme id={self.target_id}"
            else:
                msg = "Palette:Supprimer"
            IvySendMsg(msg)
            print(f"\n[FUSION REUSSIE - SUPPRIMER] -> {msg}")
            self.reset()

fusion = FusionEngine()

# --- Callbacks Ivy ---
def on_parole(agent, *args):
    texte = args[0].lower().strip()
    print(f"[Modalité Parole] Reçu : {texte}")
    fusion.start_timer()

    # Détection de l'action depuis S0
    if fusion.etat == "S0":
        if any(k in texte for k in ["creer", "créer", "crée", "dessine", "dessiner"]):
            fusion.action = "CREER"
            fusion.etat = "S2"
        elif any(k in texte for k in ["deplacer", "déplacer", "déplace", "bouge", "mets"]):
            fusion.action = "DEPLACER"
            fusion.etat = "S1"
        elif any(k in texte for k in ["supprimer", "effacer", "enlever"]):
            fusion.action = "SUPPRIMER"
            fusion.etat = "S3"

    # Détection de la couleur (Transitions vers S5 ou S6)
    for c in ["rouge", "vert", "bleu"]:
        if c in texte:
            fusion.couleur = c
            if fusion.etat == "S2":
                fusion.etat = "S5"
            elif fusion.etat == "S4":
                fusion.etat = "S6"

    # Secours vocal pour la forme si reconnue par sra5
    for f in ["rectangle", "cercle", "triangle", "losange", "rond", "ellipse"]:
        if f in texte:
            fusion.forme = "cercle" if f in ["rond", "ellipse"] else f
            if fusion.etat == "S2":
                fusion.etat = "S4"
            elif fusion.etat == "S5":
                fusion.etat = "S6"

    fusion.verifier_et_executer()

def on_geste(agent, *args):
    forme = args[0].lower().strip()
    print(f"[Modalité Geste] Forme reçue : {forme}")
    fusion.start_timer()

    fusion.forme = forme
    if fusion.etat == "S2":
        fusion.etat = "S4"
    elif fusion.etat == "S5":
        fusion.etat = "S6"

    fusion.verifier_et_executer()

def on_clic_pos(agent, *args):
    x, y = int(args[0]), int(args[1])
    print(f"[Modalité Pointage] Clic Pos X:{x} Y:{y}")
    fusion.start_timer()

    fusion.pos_x, fusion.pos_y = x, y
    if fusion.etat == "S6":
        fusion.etat = "S7"
    elif fusion.etat == "S1":
        fusion.etat = "S9"
    elif fusion.etat == "S8":
        fusion.etat = "S10"

    fusion.verifier_et_executer()

def on_clic_select(agent, *args):
    target_id = int(args[0])
    print(f"[Modalité Pointage] Clic Sélection ID:{target_id}")
    fusion.start_timer()

    fusion.target_id = target_id
    if fusion.etat == "S1":
        fusion.etat = "S8"
    elif fusion.etat == "S9":
        fusion.etat = "S10"

    fusion.verifier_et_executer()

# --- Initialisation Ivy ---
IvyInit("MoteurFusion", "Prêt", 0)
IvyStart("127.255.255.255:2010")

IvyBindMsg(on_parole, r"^sra5 Parsed='(.*?)'")
IvyBindMsg(on_geste, r"^1_Recognizer gesture=(.*)")
IvyBindMsg(on_clic_pos, r"^Palette Clic x=(\d+) y=(\d+)")
IvyBindMsg(on_clic_select, r"^Palette Select id=(\d+)")

# --- Interface Pygame ---
pygame.init()
fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Moteur de Fusion Multimodale")
police = pygame.font.SysFont("Arial", 18)
horloge = pygame.time.Clock()

def dessiner_interface():
    fenetre.fill(NOIR)
    titre = police.render("--- ÉTAT DU MOTEUR DE FUSION ---", True, BLEU)
    fenetre.blit(titre, (120, 15))

    y_offset = 55
    elements = [
        ("ÉTAT COURANT", fusion.etat),
        ("ACTION", fusion.action),
        ("FORME", fusion.forme),
        ("COULEUR", fusion.couleur),
        ("TARGET ID", fusion.target_id),
        ("POS X, Y", f"{fusion.pos_x}, {fusion.pos_y}" if fusion.pos_x else None)
    ]

    for label, val in elements:
        col = VERT if val not in [None, "defaut"] else ROUGE
        if label == "COULEUR" and val == "defaut":
            col = BLANC
        txt = police.render(f"{label} : {val}", True, col)
        fenetre.blit(txt, (40, y_offset))
        y_offset += 30

    if fusion.timestamp > 0:
        ecoule = pygame.time.get_ticks() - fusion.timestamp
        restant = max(0, TIMEOUT_MS - ecoule)
        txt_timer = police.render(f"Timeout (Time) : {restant} ms", True, ORANGE)
        fenetre.blit(txt_timer, (40, y_offset + 15))

# --- Boucle Principale ---
try:
    en_cours = True
    while en_cours:
        maintenant = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                en_cours = False

        # Gestion de l'événement temporel (Time)
        if fusion.timestamp > 0:
            if maintenant - fusion.timestamp > TIMEOUT_MS:
                print(f"[TIMEOUT / TIME] Expiration du délai dans l'état {fusion.etat}.")
                fusion.verifier_et_executer(force_timeout=True)
                fusion.reset()

        dessiner_interface()
        pygame.display.flip()
        horloge.tick(30)
finally:
    IvyStop()
    pygame.quit()
    sys.exit()