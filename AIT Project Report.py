import tkinter as tk
import random
from collections import deque
import time
from tkinter import colorchooser
import copy
import matplotlib.pyplot as plt

CELL_SIZE = 25
ROWS = 21
COLS = 21

class MazeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Solver + Game + Graphs")

        self.canvas = tk.Canvas(root, width=COLS*CELL_SIZE, height=ROWS*CELL_SIZE)
        self.canvas.pack()

        self.grid = [[0]*COLS for _ in range(ROWS)]
        self.start = (0, 0)
        self.end = (ROWS-1, COLS-1)

        self.player = list(self.start)

        self.bfs_color = "yellow"
        self.dfs_color = "orange"

        self.bfs_steps = []
        self.dfs_steps = []

        self.create_buttons()
        self.generate_maze()

        self.canvas.bind("<B1-Motion>", self.draw_wall)
        self.canvas.bind("<Button-1>", self.set_start)
        self.canvas.bind("<Button-3>", self.set_end)
        self.root.bind("<Key>", self.move_player)

    def create_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack()

        tk.Button(frame, text="Generate Maze", command=self.generate_maze).pack(side=tk.LEFT)
        tk.Button(frame, text="Solve BFS", command=self.solve_bfs).pack(side=tk.LEFT)
        tk.Button(frame, text="Solve DFS", command=self.solve_dfs).pack(side=tk.LEFT)
        tk.Button(frame, text="Compare", command=self.compare_algorithms).pack(side=tk.LEFT)
        tk.Button(frame, text="Show Graph", command=self.plot_graph).pack(side=tk.LEFT)
        tk.Button(frame, text="Reset", command=self.reset).pack(side=tk.LEFT)

        tk.Button(frame, text="BFS Color", command=self.pick_bfs_color).pack(side=tk.LEFT)
        tk.Button(frame, text="DFS Color", command=self.pick_dfs_color).pack(side=tk.LEFT)

        self.speed = tk.Scale(frame, from_=1, to=100, orient=tk.HORIZONTAL, label="Speed")
        self.speed.set(50)
        self.speed.pack(side=tk.LEFT)

        self.stats_label = tk.Label(self.root, text="Stats")
        self.stats_label.pack()

    def draw_grid(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c*CELL_SIZE, r*CELL_SIZE
                x2, y2 = x1+CELL_SIZE, y1+CELL_SIZE

                color = "#222" if self.grid[r][c] == 0 else "#eee"

                if (r, c) == self.start:
                    color = "blue"
                elif (r, c) == self.end:
                    color = "red"
                elif (r, c) == tuple(self.player):
                    color = "green"

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")

    def generate_maze(self):
        self.grid = [[0]*COLS for _ in range(ROWS)]

        def carve(r, c):
            dirs = [(0,2),(2,0),(0,-2),(-2,0)]
            random.shuffle(dirs)
            for dr, dc in dirs:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] == 0:
                    self.grid[nr][nc] = 1
                    self.grid[r+dr//2][c+dc//2] = 1
                    carve(nr, nc)

        self.grid[0][0] = 1
        carve(0, 0)
        self.grid[ROWS-1][COLS-1] = 1

        self.player = list(self.start)
        self.draw_grid()

    def animate_cell(self, r, c, color):
        x1, y1 = c*CELL_SIZE, r*CELL_SIZE
        x2, y2 = x1+CELL_SIZE, y1+CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")
        self.root.update()
        delay = int(101 - self.speed.get())
        self.root.after(delay)

    # BFS
    def solve_bfs(self):
        self.bfs_steps.clear()
        start_time = time.time()
        q = deque([(self.start[0], self.start[1], [self.start])])
        visited = set([self.start])
        nodes = 0

        while q:
            r, c, path = q.popleft()
            nodes += 1
            self.bfs_steps.append(nodes)

            self.stats_label.config(text=f"BFS Running... Nodes: {nodes}")
            self.root.update()

            if (r, c) != self.start:
                self.animate_cell(r, c, self.bfs_color)

            if (r, c) == self.end:
                for pr, pc in path:
                    self.animate_cell(pr, pc, "green")

                self.show_stats(nodes, len(path), start_time, "BFS")
                return

            for dr, dc in [(0,1),(1,0),(0,-1),(-1,0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if self.grid[nr][nc] == 1 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        q.append((nr, nc, path + [(nr, nc)]))

    # DFS
    def solve_dfs(self):
        self.dfs_steps.clear()
        start_time = time.time()
        stack = [(self.start[0], self.start[1], [self.start])]
        visited = set([self.start])
        nodes = 0

        while stack:
            r, c, path = stack.pop()
            nodes += 1
            self.dfs_steps.append(nodes)

            self.stats_label.config(text=f"DFS Running... Nodes: {nodes}")
            self.root.update()

            if (r, c) != self.start:
                self.animate_cell(r, c, self.dfs_color)

            if (r, c) == self.end:
                for pr, pc in path:
                    self.animate_cell(pr, pc, "green")

                self.show_stats(nodes, len(path), start_time, "DFS")
                return

            for dr, dc in [(0,1),(1,0),(0,-1),(-1,0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if self.grid[nr][nc] == 1 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc, path + [(nr, nc)]))

    # Compare
    def compare_algorithms(self):
        grid_copy = copy.deepcopy(self.grid)
        bfs = self.run_bfs(grid_copy)
        dfs = self.run_dfs(grid_copy)

        self.stats_label.config(
            text=f"BFS Nodes:{bfs[0]} Path:{bfs[1]} Time:{bfs[2]}s | "
                 f"DFS Nodes:{dfs[0]} Path:{dfs[1]} Time:{dfs[2]}s"
        )

    def run_bfs(self, grid):
        start = time.time()
        q = deque([(self.start[0], self.start[1], [self.start])])
        visited = set([self.start])
        nodes = 0

        while q:
            r, c, path = q.popleft()
            nodes += 1
            if (r, c) == self.end:
                return nodes, len(path), round(time.time()-start, 3)

            for dr, dc in [(0,1),(1,0),(0,-1),(-1,0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if grid[nr][nc] == 1 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        q.append((nr, nc, path + [(nr, nc)]))

    def run_dfs(self, grid):
        start = time.time()
        stack = [(self.start[0], self.start[1], [self.start])]
        visited = set([self.start])
        nodes = 0

        while stack:
            r, c, path = stack.pop()
            nodes += 1
            if (r, c) == self.end:
                return nodes, len(path), round(time.time()-start, 3)

            for dr, dc in [(0,1),(1,0),(0,-1),(-1,0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if grid[nr][nc] == 1 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc, path + [(nr, nc)]))

    # GRAPH SYSTEM
    def plot_graph(self):
        grid_copy = copy.deepcopy(self.grid)

        self.bfs_steps.clear()
        self.dfs_steps.clear()

        self.run_bfs_graph(grid_copy)
        self.run_dfs_graph(grid_copy)

        win = tk.Toplevel(self.root)
        win.title("Select Chart Type")

        tk.Button(win, text="Line Chart", command=self.show_line).pack(fill="x")
        tk.Button(win, text="Pie Chart", command=self.show_pie).pack(fill="x")
        tk.Button(win, text="Histogram", command=self.show_hist).pack(fill="x")
        tk.Button(win, text="Gantt Chart", command=self.show_gantt).pack(fill="x")

    def run_bfs_graph(self, grid):
        q = deque([self.start])
        visited = set([self.start])
        nodes = 0

        while q:
            r, c = q.popleft()
            nodes += 1
            self.bfs_steps.append(nodes)

            if (r, c) == self.end:
                return

            for dr, dc in [(0,1),(1,0),(0,-1),(-1,0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if grid[nr][nc] == 1 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        q.append((nr, nc))

    def run_dfs_graph(self, grid):
        stack = [self.start]
        visited = set([self.start])
        nodes = 0

        while stack:
            r, c = stack.pop()
            nodes += 1
            self.dfs_steps.append(nodes)

            if (r, c) == self.end:
                return

            for dr, dc in [(0,1),(1,0),(0,-1),(-1,0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if grid[nr][nc] == 1 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc))

    def show_line(self):
        plt.figure()
        plt.plot(self.bfs_steps)
        plt.plot(self.dfs_steps)
        plt.xlabel("Steps")
        plt.ylabel("Visited Nodes")
        plt.title("BFS vs DFS Line Chart")
        plt.show()

    def show_pie(self):
        plt.figure()
        plt.pie([len(self.bfs_steps), len(self.dfs_steps)],
                labels=["BFS", "DFS"], autopct="%1.1f%%")
        plt.title("Pie Chart")
        plt.show()

    def show_hist(self):
        plt.figure()
        plt.hist(self.bfs_steps)
        plt.hist(self.dfs_steps)
        plt.title("Histogram")
        plt.show()

    def show_gantt(self):
        plt.figure()
        plt.barh(["BFS"], [len(self.bfs_steps)])
        plt.barh(["DFS"], [len(self.dfs_steps)])
        plt.title("Gantt Chart")
        plt.show()

    # GAME
    def move_player(self, event):
        r, c = self.player
        moves = {"Up":(-1,0),"Down":(1,0),"Left":(0,-1),"Right":(0,1)}

        if event.keysym in moves:
            dr, dc = moves[event.keysym]
            nr, nc = r+dr, c+dc

            if 0 <= nr < ROWS and 0 <= nc < COLS:
                if self.grid[nr][nc] == 1:
                    self.player = [nr, nc]
                    self.draw_grid()

                    if (nr, nc) == self.end:
                        self.stats_label.config(text="🎉 You Won!")

    def show_stats(self, nodes, path_len, start_time, algo):
        self.stats_label.config(
            text=f"{algo} Nodes:{nodes} Path:{path_len} Time:{round(time.time()-start_time,3)}s"
        )

    def pick_bfs_color(self):
        c = colorchooser.askcolor()[1]
        if c: self.bfs_color = c

    def pick_dfs_color(self):
        c = colorchooser.askcolor()[1]
        if c: self.dfs_color = c

    def draw_wall(self, event):
        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS:
            self.grid[r][c] = 0
            self.draw_grid()

    def set_start(self, event):
        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE
        if self.grid[r][c] == 1:
            self.start = (r, c)
            self.player = list(self.start)
            self.draw_grid()

    def set_end(self, event):
        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE
        if self.grid[r][c] == 1:
            self.end = (r, c)
            self.draw_grid()

    def reset(self):
        self.player = list(self.start)
        self.draw_grid()

root = tk.Tk()
app = MazeGUI(root)
root.mainloop()