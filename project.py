import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns


class DiskScheduler:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced Disk Scheduling Simulator")
        self.root.geometry("1250x820")
        self.root.configure(bg="#e9edf5")

        # ttk theme
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TLabel", font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI", 11), padding=4)
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"))

        # animation state vars
        self.anim_after_id = None
        self.anim_path = []
        self.anim_index = 0
        self.anim_disk_size = 0
        self.anim_algo_name = ""
        self.anim_canvas_width = 600
        self.anim_padding_x = 40
        self.anim_y = 100
        self.anim_delay = 450
        self.head_item = None
        self.step_text_item = None

        self.create_widgets()

    # ───────────────── UI ─────────────────
    def create_widgets(self):
        # Header
        header = ttk.Label(
            self.root,
            text="Advanced Disk Scheduling Simulator",
            style="Header.TLabel",
            anchor="center",
        )
        header.pack(pady=(10, 5))

        # TOP: input + buttons
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=20, pady=5)

        # Input group
        input_frame = ttk.LabelFrame(top_frame, text="Input Parameters")
        input_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Label(input_frame, text="Initial Head Position:").grid(
            row=0, column=0, padx=8, pady=5, sticky="e"
        )
        self.head_entry = ttk.Entry(input_frame, width=10)
        self.head_entry.grid(row=0, column=1, pady=5, sticky="w")
        self.head_entry.insert(0, "50")

        ttk.Label(input_frame, text="Disk Size (0 to):").grid(
            row=0, column=2, padx=8, pady=5, sticky="e"
        )
        self.size_entry = ttk.Entry(input_frame, width=10)
        self.size_entry.grid(row=0, column=3, pady=5, sticky="w")
        self.size_entry.insert(0, "199")

        ttk.Label(
            input_frame, text="Request Queue (comma / space separated):"
        ).grid(row=1, column=0, columnspan=2, padx=8, pady=5, sticky="e")
        self.queue_entry = ttk.Entry(input_frame, width=50)
        self.queue_entry.grid(row=1, column=2, columnspan=2, pady=5, sticky="w")
        self.queue_entry.insert(0, "98, 183, 37, 122, 14, 124, 65, 67")

        ttk.Label(input_frame, text="SCAN Direction:").grid(
            row=2, column=0, padx=8, pady=5, sticky="e"
        )
        self.direction_var = tk.StringVar(value="right")
        ttk.Radiobutton(
            input_frame, text="Right", variable=self.direction_var, value="right"
        ).grid(row=2, column=1, sticky="w")
        ttk.Radiobutton(
            input_frame, text="Left", variable=self.direction_var, value="left"
        ).grid(row=2, column=2, sticky="w")

        # Buttons
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(side=tk.RIGHT, padx=(10, 0))

        self.sim_btn = ttk.Button(
            btn_frame, text="Simulate All Algorithms", command=self.simulate
        )
        self.sim_btn.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.clear_btn = ttk.Button(btn_frame, text="Reset", command=self.clear)
        self.clear_btn.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        # MIDDLE: text output
        output_frame = ttk.LabelFrame(self.root, text="Simulation Output")
        output_frame.pack(fill=tk.BOTH, expand=False, padx=20, pady=(5, 5))

        self.result_text = tk.Text(
            output_frame,
            height=11,
            wrap="word",
            font=("Consolas", 10),
            bd=0,
            padx=6,
            pady=6,
        )
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scroll = ttk.Scrollbar(output_frame, command=self.result_text.yview)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.configure(yscrollcommand=scroll.set)

        # BOTTOM: Visual area (animation + plots)
        visuals_group = ttk.LabelFrame(self.root, text="Visual Analysis")
        visuals_group.pack(fill=tk.BOTH, expand=True, padx=20, pady=(5, 10))

        # Control bar for animation algo selection
        control_frame = ttk.Frame(visuals_group)
        control_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=(5, 0))

        ttk.Label(control_frame, text="Animation Algorithm: ").pack(side=tk.LEFT)
        self.anim_algo_var = tk.StringVar(value="FCFS")
        self.anim_algo_combo = ttk.Combobox(
            control_frame,
            textvariable=self.anim_algo_var,
            values=["FCFS", "SSTF", "SCAN", "C-SCAN"],
            state="readonly",
            width=10,
        )
        self.anim_algo_combo.pack(side=tk.LEFT, padx=(0, 10))

        # Split: left animation, right plots
        main_visual_frame = ttk.Frame(visuals_group)
        main_visual_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Animation frame
        anim_frame = ttk.LabelFrame(main_visual_frame, text="Head Movement Animation")
        anim_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.anim_canvas = tk.Canvas(
            anim_frame,
            bg="#101826",
            height=250,
            highlightthickness=0,
        )
        self.anim_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 5))

        self.anim_status = ttk.Label(
            anim_frame,
            text="Press 'Simulate All Algorithms' to start the animation.",
        )
        self.anim_status.pack(anchor="w", padx=12, pady=(0, 10))

        # Plot frame
        self.plot_frame = ttk.LabelFrame(
            main_visual_frame, text="Comparison Charts"
        )
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(
            self.root, textvariable=self.status_var, anchor="w", relief=tk.SUNKEN
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ──────────────── CORE ALGO LOGIC ────────────────
    def parse_input(self):
        try:
            head = int(self.head_entry.get())
            size = int(self.size_entry.get())
            queue = [
                int(x)
                for x in self.queue_entry.get().replace(",", " ").split()
                if x.strip().lstrip("-").isdigit()
            ]
            if not (0 <= head <= size):
                raise ValueError
            if any(not (0 <= x <= size) for x in queue):
                raise ValueError
            return head, size, queue
        except Exception:
            messagebox.showerror(
                "Invalid Input",
                "Fix your inputs:\n"
                "- Head and disk size must be integers\n"
                "- Requests must be integers between 0 and disk size.",
            )
            return None, None, None

    def fcfs(self, head, queue):
        order = [head] + queue[:]
        movement = sum(abs(order[i] - order[i + 1]) for i in range(len(order) - 1))
        return order, movement

    def sstf(self, head, queue):
        queue = queue[:]
        order = [head]
        current = head

        while queue:
            next_track = min(queue, key=lambda x: abs(x - current))
            order.append(next_track)
            queue.remove(next_track)
            current = next_track

        movement = sum(abs(order[i] - order[i + 1]) for i in range(len(order) - 1))
        return order, movement

    def scan(self, head, queue, size, direction="right"):
        queue = sorted(queue)
        order = [head]
        left = [x for x in queue if x < head]
        right = [x for x in queue if x >= head]

        if direction == "right":
            order += right
            if order[-1] != size:
                order.append(size)
            order += sorted(left, reverse=True)
        else:
            order += sorted(left, reverse=True)
            if order[-1] != 0:
                order.append(0)
            order += right

        movement = sum(abs(order[i] - order[i + 1]) for i in range(len(order) - 1))
        return order, movement

    def cscan(self, head, queue, size):
        queue = sorted(queue)
        order = [head]
        right = [x for x in queue if x >= head]
        left = [x for x in queue if x < head]

        order += right
        if order[-1] != size:
            order.append(size)
        order.append(0)
        order += left

        movement = sum(abs(order[i] - order[i + 1]) for i in range(len(order) - 1))
        return order, movement

    # ──────────────── SIM + PLOTS + ANIM ────────────────
    def simulate(self):
        head, size, queue = self.parse_input()
        if queue is None:
            return

        if len(queue) == 0:
            messagebox.showwarning("Empty Queue", "Enter at least one request.")
            return

        self.status_var.set("Running simulation...")
        self.root.update_idletasks()

        direction = self.direction_var.get()

        results = {
            "FCFS": self.fcfs(head, queue),
            "SSTF": self.sstf(head, queue),
            "SCAN": self.scan(head, queue, size, direction),
            "C-SCAN": self.cscan(head, queue, size),
        }

        # clear plot frame
        for widget in self.plot_frame.winfo_children():
            widget.destroy()

        # text output
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(
            tk.END, f"Initial Head: {head} | Disk Size: 0–{size}\n", "header"
        )
        self.result_text.insert(tk.END, f"Request Queue: {queue}\n\n")

        for algo, (order, mov) in results.items():
            avg = mov / len(queue) if queue else 0
            self.result_text.insert(tk.END, f"{algo}\n", "algo")
            self.result_text.insert(
                tk.END, f"Order: {' → '.join(map(str, order))}\n"
            )
            self.result_text.insert(
                tk.END,
                f"Total Head Movement: {mov} | Average per request: {avg:.2f}\n\n",
            )

        self.result_text.tag_configure("header", font=("Consolas", 10, "bold"))
        self.result_text.tag_configure("algo", font=("Consolas", 10, "bold"))

        # ----- Matplotlib charts -----
        sns.set_theme(style="darkgrid")
        fig = plt.figure(figsize=(6.5, 4.5))

        # Line plot
        ax1 = fig.add_subplot(1, 2, 1)
        for algo, (order, _) in results.items():
            ax1.plot(range(len(order)), order, marker="o", label=algo)
        ax1.set_title("Head Movement vs Step")
        ax1.set_xlabel("Step")
        ax1.set_ylabel("Track")
        ax1.grid(True, linestyle="--", alpha=0.5)
        ax1.legend(fontsize=8)

        # Bar plot
        ax2 = fig.add_subplot(1, 2, 2)
        algos = list(results.keys())
        movements = [results[a][1] for a in algos]
        sns.barplot(x=algos, y=movements, ax=ax2)
        ax2.set_title("Total Head Movement")
        ax2.set_ylabel("Total Movement")

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        def save():
            fpath = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
            )
            if fpath:
                fig.savefig(fpath, dpi=150)
                messagebox.showinfo("Saved", f"Graph saved to:\n{fpath}")

        save_btn = ttk.Button(self.plot_frame, text="Save Graph as Image", command=save)
        save_btn.pack(pady=(0, 8))

        # ----- Start animation -----
        algo_for_anim = self.anim_algo_var.get()
        path_for_anim, _ = results[algo_for_anim]
        self.start_animation(algo_for_anim, path_for_anim, size)

        self.status_var.set("Simulation complete.")

    # ──────────────── ANIMATION HELPERS ────────────────
    def track_to_x(self, track):
        size = max(self.anim_disk_size, 1)
        usable = self.anim_canvas_width - 2 * self.anim_padding_x
        return self.anim_padding_x + (track / size) * usable

    def start_animation(self, algo_name, path, disk_size):
        # cancel old animation if any
        if self.anim_after_id is not None:
            self.root.after_cancel(self.anim_after_id)
            self.anim_after_id = None

        self.anim_canvas.delete("all")
        self.anim_canvas.update_idletasks()

        self.anim_canvas_width = max(self.anim_canvas.winfo_width(), 500)
        height = max(self.anim_canvas.winfo_height(), 200)
        self.anim_disk_size = disk_size
        self.anim_padding_x = 45
        self.anim_y = height // 2

        self.anim_path = path
        self.anim_index = 0
        self.anim_algo_name = algo_name

        # baseline
        self.anim_canvas.create_line(
            self.anim_padding_x,
            self.anim_y,
            self.anim_canvas_width - self.anim_padding_x,
            self.anim_y,
            fill="#ffffff",
            width=2,
        )

        # tick marks for visited tracks
        unique_tracks = sorted(set(path[1:]))
        for t in unique_tracks:
            x = self.track_to_x(t)
            self.anim_canvas.create_line(
                x, self.anim_y - 8, x, self.anim_y + 8, fill="#7fd3ff"
            )
            self.anim_canvas.create_text(
                x,
                self.anim_y - 12,
                text=str(t),
                fill="#a0c8ff",
                font=("Segoe UI", 8),
            )

        # starting head
        x0 = self.track_to_x(path[0])
        r = 11
        self.head_item = self.anim_canvas.create_oval(
            x0 - r, self.anim_y - r, x0 + r, self.anim_y + r,
            fill="#00e676",
            outline="",
        )

        self.step_text_item = self.anim_canvas.create_text(
            self.anim_canvas_width - self.anim_padding_x,
            self.anim_y - 28,
            text=f"Step 0 | Track {path[0]}",
            fill="#ffffff",
            font=("Segoe UI", 10, "bold"),
        )

        self.anim_status.config(text=f"Animating {algo_name} head movement...")
        self.anim_after_id = self.root.after(self.anim_delay, self.animate_step)

    def animate_step(self):
        if self.anim_index >= len(self.anim_path) - 1:
            self.anim_status.config(
                text=f"{self.anim_algo_name} animation finished "
                     f"(steps: {len(self.anim_path) - 1})."
            )
            self.anim_after_id = None
            return

        self.anim_index += 1
        current_track = self.anim_path[self.anim_index]
        x = self.track_to_x(current_track)
        y = self.anim_y
        r = 11
        self.anim_canvas.coords(self.head_item, x - r, y - r, x + r, y + r)
        self.anim_canvas.itemconfigure(
            self.step_text_item,
            text=f"Step {self.anim_index} | Track {current_track}",
        )

        # queue next frame
        self.anim_after_id = self.root.after(self.anim_delay, self.animate_step)

    # ──────────────── RESET ────────────────
    def clear(self):
        if self.anim_after_id is not None:
            self.root.after_cancel(self.anim_after_id)
            self.anim_after_id = None

        self.head_entry.delete(0, tk.END)
        self.size_entry.delete(0, tk.END)
        self.queue_entry.delete(0, tk.END)
        self.result_text.delete("1.0", tk.END)

        for widget in self.plot_frame.winfo_children():
            widget.destroy()

        self.anim_canvas.delete("all")
        self.anim_status.config(
            text="Press 'Simulate All Algorithms' to start the animation."
        )

        self.head_entry.insert(0, "50")
        self.size_entry.insert(0, "199")
        self.queue_entry.insert(0, "98, 183, 37, 122, 14, 124, 65, 67")
        self.direction_var.set("right")
        self.anim_algo_var.set("FCFS")
        self.status_var.set("Ready")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = DiskScheduler()
    app.run()
