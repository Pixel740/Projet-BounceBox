import tkinter as tk
import math
import random

class BounceBox(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bounce Box - Édition Freebox")
        
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda e: self.destroy())
        
        self.bg_color = "#2b591c" 
        self.configure(bg=self.bg_color)

        self.canvas = tk.Canvas(self, bg=self.bg_color, highlightthickness=5, highlightbackground="#11220b")
        self.canvas.place(relx=0.02, rely=0.05, relwidth=0.65, relheight=0.9)
        
        self.info_label = tk.Label(self, text="AU TOUR DE : ROUGE", font=("Verdana", 28, "bold"), bg=self.bg_color, fg="#ff4444")
        self.info_label.place(relx=0.7, rely=0.1)
        
        self.score_label = tk.Label(self, text="Rouge : 0 / 5\nBleu : 0 / 5", font=("Verdana", 24, "bold"), bg=self.bg_color, fg="white", justify="left")
        self.score_label.place(relx=0.7, rely=0.3)

        instructions = (
            "BUT DU JEU :\n"
            "1. Touche une bille grise pour la colorer.\n"
            "2. Touche ta propre couleur pour la faire\n"
            "   disparaître et marquer 1 point !\n\n"
            "CONTRÔLES :\n"
            "- Clique sur la Blanche, tire et relâche.\n"
            "- ÉCHAP pour quitter."
        )
        self.tuto_label = tk.Label(self, text=instructions, font=("Verdana", 14), bg=self.bg_color, fg="#dddddd", justify="left")
        self.tuto_label.place(relx=0.7, rely=0.55)

        self.reset_btn = tk.Button(self, text="Relancer une partie", command=self.init_game, font=("Verdana", 16, "bold"), bg="#eeeeee", cursor="hand2")
        self.reset_btn.place(relx=0.7, rely=0.85)
        
        # --- TAILLE DES BILLES AGRANDIE ---
        self.radius = 35 
        self.is_aiming = False
        self.moving = False
        
        self.update_idletasks()
        self.init_game()
        self.update_physics()

    def init_game(self):
        self.canvas.delete("all")
        self.balls = []
        self.turn = "red"
        
        # Nouveaux scores (basés sur les billes disparues)
        self.score_red = 0
        self.score_blue = 0
        
        self.info_label.config(text="AU TOUR DE : ROUGE", fg="#ff4444")
        self.update_score()
        
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw <= 1: cw, ch = 800, 600
        
        self.white_ball = self.create_ball(cw // 2, ch - 120, "white")
        
        # Création des billes avec vérification de chevauchement
        for _ in range(11):
            placed = False
            attempts = 0
            while not placed and attempts < 100:
                rx = random.randint(self.radius + 10, cw - self.radius - 10)
                ry = random.randint(self.radius + 10, ch - 200)
                too_close = False
                for b in self.balls:
                    if math.hypot(rx - b['x'], ry - b['y']) < self.radius * 2 + 5:
                        too_close = True
                        break
                if not too_close:
                    self.create_ball(rx, ry, "grey")
                    placed = True
                attempts += 1
                    
        self.aim_line = self.canvas.create_line(0,0,0,0, fill="#ffffff", width=4, dash=(10, 5), state=tk.HIDDEN)
        
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def create_ball(self, x, y, color):
        color_hex = self.get_hex(color)
        item = self.canvas.create_oval(x-self.radius, y-self.radius, x+self.radius, y+self.radius, fill=color_hex, outline="#111111", width=3)
        ball = {'id': item, 'x': float(x), 'y': float(y), 'vx': 0.0, 'vy': 0.0, 'color': color, 'to_remove': False}
        self.balls.append(ball)
        return ball

    def get_hex(self, color):
        if color == "red": return "#ff4444"
        if color == "blue": return "#4488ff"
        if color == "grey": return "#9e9e9e"
        if color == "white": return "#ffffff"
        return color

    def update_score(self):
        self.score_label.config(text=f"Rouge : {self.score_red} / 5\nBleu : {self.score_blue} / 5")
        
        if self.score_red >= 5:
            self.info_label.config(text="🏆 ROUGE GAGNE !", fg="#ff4444")
            self.canvas.unbind("<ButtonPress-1>")
        elif self.score_blue >= 5:
            self.info_label.config(text="🏆 BLEU GAGNE !", fg="#4488ff")
            self.canvas.unbind("<ButtonPress-1>")

    def change_turn(self):
        self.turn = "blue" if self.turn == "red" else "red"
        color_hex = "#ff4444" if self.turn == "red" else "#4488ff"
        nom = "ROUGE" if self.turn == "red" else "BLEU"
        self.info_label.config(text=f"AU TOUR DE : {nom}", fg=color_hex)

    def on_press(self, event):
        if self.moving: return
        dist = math.hypot(event.x - self.white_ball['x'], event.y - self.white_ball['y'])
        if dist < self.radius * 2: 
            self.is_aiming = True
            self.aim_start = (self.white_ball['x'], self.white_ball['y'])
            self.canvas.itemconfig(self.aim_line, state=tk.NORMAL)
            self.canvas.coords(self.aim_line, self.aim_start[0], self.aim_start[1], event.x, event.y)

    def on_drag(self, event):
        if self.is_aiming:
            self.canvas.coords(self.aim_line, self.aim_start[0], self.aim_start[1], event.x, event.y)

    def on_release(self, event):
        if self.is_aiming:
            self.is_aiming = False
            self.canvas.itemconfig(self.aim_line, state=tk.HIDDEN)
            dx = self.aim_start[0] - event.x
            dy = self.aim_start[1] - event.y
            self.white_ball['vx'] = dx * 0.15 
            self.white_ball['vy'] = dy * 0.15
            self.moving = True
            self.touched_this_turn = []

    def update_physics(self):
        friction = 0.985  
        min_vel = 0.2   
        
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        any_moving = False

        for b in self.balls:
            if b['to_remove']: continue
            b['x'] += b['vx']
            b['y'] += b['vy']
            b['vx'] *= friction
            b['vy'] *= friction

            if abs(b['vx']) < min_vel: b['vx'] = 0
            if abs(b['vy']) < min_vel: b['vy'] = 0
            if b['vx'] != 0 or b['vy'] != 0: any_moving = True

            if b['x'] - self.radius < 0:
                b['x'] = self.radius
                b['vx'] *= -0.8
            elif b['x'] + self.radius > cw:
                b['x'] = cw - self.radius
                b['vx'] *= -0.8
                
            if b['y'] - self.radius < 0:
                b['y'] = self.radius
                b['vy'] *= -0.8
            elif b['y'] + self.radius > ch:
                b['y'] = ch - self.radius
                b['vy'] *= -0.8

        for i in range(len(self.balls)):
            for j in range(i+1, len(self.balls)):
                b1, b2 = self.balls[i], self.balls[j]
                if b1['to_remove'] or b2['to_remove']: continue
                
                dx, dy = b2['x'] - b1['x'], b2['y'] - b1['y']
                dist = math.hypot(dx, dy)
                
                if dist < self.radius * 2 and dist > 0:
                    overlap = (self.radius * 2 - dist) / 2
                    nx, ny = dx / dist, dy / dist
                    b1['x'] -= nx * overlap
                    b1['y'] -= ny * overlap
                    b2['x'] += nx * overlap
                    b2['y'] += ny * overlap
                    
                    dvx, dvy = b2['vx'] - b1['vx'], b2['vy'] - b1['vy']
                    p = nx * dvx + ny * dvy
                    
                    if p < 0:
                        b1['vx'] += p * nx * 0.95
                        b1['vy'] += p * ny * 0.95
                        b2['vx'] -= p * nx * 0.95
                        b2['vy'] -= p * ny * 0.95
                        
                    self.handle_game_rules(b1, b2)

        # Nettoyage des billes capturées et redessin
        balls_to_keep = []
        for b in self.balls:
            if b['to_remove']:
                self.canvas.delete(b['id'])
            else:
                self.canvas.coords(b['id'], b['x']-self.radius, b['y']-self.radius, b['x']+self.radius, b['y']+self.radius)
                balls_to_keep.append(b)
        self.balls = balls_to_keep

        if self.moving and not any_moving:
            self.moving = False
            self.change_turn()

        self.after(16, self.update_physics)

    def handle_game_rules(self, b1, b2):
        if b1['color'] == "white" or b2['color'] == "white":
            other = b2 if b1['color'] == "white" else b1
            
            if other['id'] not in getattr(self, 'touched_this_turn', []):
                
                if other['color'] == "grey":
                    other['color'] = self.turn
                    self.canvas.itemconfig(other['id'], fill=self.get_hex(self.turn))
                    
                elif other['color'] == self.turn:
                    # NOUVELLE RÈGLE : La bille disparaît, on marque 1 point
                    other['to_remove'] = True
                    if self.turn == "red": self.score_red += 1
                    else: self.score_blue += 1
                    
                elif other['color'] != "white":
                    # Bille de l'adversaire : redevient grise
                    other['color'] = "grey"
                    self.canvas.itemconfig(other['id'], fill=self.get_hex("grey"))
                
                self.touched_this_turn.append(other['id'])
                self.update_score()

if __name__ == "__main__":
    app = BounceBox()
    app.mainloop()