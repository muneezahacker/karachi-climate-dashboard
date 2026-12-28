import os
import numpy as np
import customtkinter as ctk
from project import load_data

os.chdir(os.path.dirname(os.path.abspath(__file__)))

BG, SIDE, CARD, LINE = "#f7f5fb", "#ffffff", "#ffffff", "#e7e3f1"
INK, GREY, PURPLE = "#1f1b3d", "#6b6785", "#6d4fc4"
ORANGE, RED, BLUE, PEACH = "#e8912d", "#d9534f", "#3b82c4", "#fdebd0"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

df = load_data()
YEARS = [str(y) for y in sorted(df["year"].unique())]

ctk.set_appearance_mode("light")
app = ctk.CTk(fg_color=BG)
app.title("Karachi Climate Intelligence")
app.geometry("1280x720")
S = ctk.ScalingTracker.get_window_scaling(app)      # Windows screen zoom


def font(size, bold=False, family="Segoe UI"):      # for widgets
    return (family, size, "bold" if bold else "normal")


def cf(size, bold=False, family="Segoe UI"):        # for drawings
    return (family, -int(size * S), "bold" if bold else "normal")


def canvas_box(parent, height, draw, bg=CARD):
    c = ctk.CTkCanvas(parent, height=int(height * S), width=100, bg=bg, highlightthickness=0)
    c.bind("<Configure>", lambda e: (c.delete("all"), draw(c, e.width / S, e.height / S)))
    return c


def text(c, x, y, words, size=12, colour=INK, bold=False, anchor="w", family="Segoe UI"):
    c.create_text(x * S, y * S, text=words, fill=colour, anchor=anchor,
                  font=cf(size, bold, family))


def shape(c, kind, coords, **options):
    getattr(c, "create_" + kind)(*[v * S for v in coords], **options)


def chart(parent, title, labels, series, bars=False, trend=False, height=250):
    """series = [(name, values, colour)]"""
    def draw(c, w, h):
        every = [v for _, values, _ in series for v in values]
        low = 0 if bars else min(every) - 1
        top = max(every) * 1.1 if bars else max(every) + 1
        top = top if top > low else low + 1
        step = (w - 60) / len(labels)

        def y(v):
            return h - 28 - (v - low) / (top - low) * (h - 80)

        text(c, 14, 20, title, 15, bold=True)
        for i in range(5):
            v = low + (top - low) * i / 4
            shape(c, "line", (42, y(v), w - 12, y(v)), fill=LINE)
            text(c, 36, y(v), f"{v:.1f}" if top - low < 8 else f"{v:.0f}", 10, GREY, anchor="e")
        for i, label in enumerate(labels):
            if len(labels) <= 12 or i % 5 == 0:
                text(c, 45 + step * (i + .5), h - 12, label, 10, GREY, anchor="center")
        for n, (name, values, colour) in enumerate(series):
            text(c, 14 + n * 130, 42, "● " + name, 11, colour)
            xs = [45 + step * (i + .5) for i in range(len(values))]
            if bars:
                width = step * .7 / len(series)
                for x, v in zip(xs, values):
                    left = x - step * .35 + n * width
                    shape(c, "rectangle", (left, y(v), left + width - 1, y(0)),
                          fill=colour, width=0)
                continue
            for i in range(len(values)):
                x, yy = xs[i], y(values[i])
                if i:
                    shape(c, "line", (xs[i - 1], y(values[i - 1]), x, yy), fill=colour, width=2 * S)
                shape(c, "oval", (x - 3, yy - 3, x + 3, yy + 3), fill=colour, outline=colour)
            if trend and len(values) > 1:
                slope, start = np.polyfit(range(len(values)), values, 1)
                end = start + slope * (len(values) - 1)
                shape(c, "line", (xs[0], y(start), xs[-1], y(end)), fill=PURPLE, dash=(6, 4))

    return canvas_box(parent, height, draw)


def hero(parent, average, period):
    photo = {}

    def draw(c, w, h):
        text(c, 24, 42, "Is Karachi", 36, bold=True, family="Georgia")
        text(c, 24, 88, "Getting Hotter?", 36, ORANGE, True, family="Georgia")
        text(c, 26, 128, "Temperature and rainfall trends in Karachi", 13, GREY)
        x = w * .60
        if os.path.exists("mazar.jpg"):                 # your own photo, if present
            from PIL import Image, ImageTk
            image = Image.open("mazar.jpg").convert("RGB")
            image.thumbnail((int(340 * S), int(h * S)))
            photo["img"] = ImageTk.PhotoImage(image)
            c.create_image(x * S, h * S / 2, image=photo["img"])
        else:                                           # drawing of Mazar-e-Quaid
            stone, dark = "#d9c6a5", "#8a7455"
            shape(c, "rectangle", (x - 110, 138, x + 110, 148), fill=dark, width=0)
            shape(c, "polygon", (x - 80, 138, x - 62, 66, x + 62, 66, x + 80, 138), fill=stone)
            shape(c, "rectangle", (x - 45, 52, x + 45, 66), fill=dark, width=0)
            shape(c, "arc", (x - 40, 14, x + 40, 90), start=0, extent=180, fill=stone, outline=stone)
            for dx in (-38, 0, 38):
                shape(c, "polygon", (x + dx - 12, 138, x + dx - 12, 106, x + dx, 86,
                                     x + dx + 12, 106, x + dx + 12, 138), fill=dark, smooth=False)
        text(c, w - 20, 60, f"{average:.1f}°C", 34, bold=True, anchor="e", family="Georgia")
        text(c, w - 20, 96, "Average temperature", 12, GREY, anchor="e")
        text(c, w - 20, 116, period, 12, GREY, anchor="e")

    return canvas_box(parent, 160, draw, bg="#fdf3e7")


def card(parent, column, title, value, colour, spark):
    def draw(c, w, h):
        text(c, 14, 20, title, 12, GREY)
        text(c, 14, 46, value, 22, bold=True)
        if len(spark) > 1:
            low, gap = min(spark), (max(spark) - min(spark)) or 1
            points = []
            for i, v in enumerate(spark):
                points += [14 + i * (w - 28) / (len(spark) - 1), 92 - (v - low) / gap * 24]
            shape(c, "line", points, fill=colour, width=2 * S)

    parent.grid_columnconfigure(column, weight=1, uniform="card")
    canvas_box(parent, 100, draw).grid(row=0, column=column, sticky="ew", padx=5)


def note(parent, title, message, colour=CARD):
    box = ctk.CTkFrame(parent, fg_color=colour, corner_radius=14)
    box.pack(fill="x", pady=(0, 10))
    ctk.CTkLabel(box, text=title, font=font(17, True), text_color=INK).pack(anchor="w", padx=14, pady=(10, 4))
    ctk.CTkLabel(box, text=message, font=font(13), text_color=INK, justify="left",
                 wraplength=230).pack(anchor="w", padx=14, pady=(0, 12))


def show(page):
    for widget in body.winfo_children():
        widget.destroy()
    start, end = sorted([int(start_box.get()), int(end_box.get())])
    data = df[df["year"].between(start, end)]
    by_year = data.groupby("year")
    years = [str(y) for y in by_year.groups]
    temps = by_year["avg_temp"].mean().tolist()
    rain = by_year["rain"].sum().tolist()
    hot = (data["feels_like"] >= 40).groupby(data["year"]).sum().tolist()

    def month_temp(d):
        return d.groupby("month")["avg_temp"].mean().tolist()

    def month_rain(d):
        return d.groupby(["year", "month"])["rain"].sum().groupby("month").mean().tolist()

    def trend_chart(parent, height=280):
        return chart(parent, "Temperature trend (°C)", years,
                     [("Yearly average", temps, ORANGE)], trend=True, height=height)

    if page == "Temperature":
        trend_chart(body, 420).pack(fill="x")
    elif page == "Rainfall":
        chart(body, "Total rain per year (mm)", years, [("Rain", rain, BLUE)],
              bars=True, height=420).pack(fill="x")
    elif page == "Heat trends":
        chart(body, "Days that felt 40 °C or more", years, [("Days", hot, RED)],
              bars=True, height=420).pack(fill="x")
    elif page == "Birthday weather":
        birthday()
    elif page == "About":
        note(body, "About this project", "Python, pandas and CustomTkinter.\n"
             "Data: Open-Meteo Historical Weather API (model-based estimates).")
    else:
        hero(body, data["avg_temp"].mean(), f"{start} to {end}").pack(fill="x", pady=(0, 10))
        change = np.polyfit(range(len(temps)), temps, 1)[0] * 10 if len(temps) > 1 else 0
        if len(temps) < 2:
            word, verdict = "Select 2+ years", "Choose at least two years to see a trend."
        elif change > 0.1:
            word, verdict = "Rising ↗", "Yes, it is getting warmer in this data."
        elif change < -0.1:
            word, verdict = "Falling ↘", "No, it got cooler in this data."
        else:
            word, verdict = "Stable →", "No clear warming or cooling in this data."

        cards = ctk.CTkFrame(body, fg_color=BG)
        cards.pack(fill="x", pady=(0, 10))
        card(cards, 0, "Temperature trend", word, RED, temps)
        card(cards, 1, "Rainfall per year", f"{np.mean(rain):.0f} mm", BLUE, rain)
        card(cards, 2, "Days 40°C+ (total)", str(int(sum(hot))), ORANGE, hot)
        card(cards, 3, "Data period", f"{start}–{end}", PURPLE, [])

        middle = ctk.CTkFrame(body, fg_color=BG)
        middle.pack(fill="x", pady=(0, 10))
        side_panel = ctk.CTkFrame(middle, fg_color=BG)
        side_panel.pack(side="right", fill="y", padx=(10, 0))
        trend_chart(middle).pack(side="left", fill="both", expand=True)
        wettest = MONTHS[int(np.argmax(month_rain(data)))]
        note(side_panel, "Key findings", f"✔ Trend: {change:+.2f} °C per decade\n"
             f"✔ {np.mean(hot):.0f} very hot days per year\n✔ Wettest month: {wettest}")
        note(side_panel, "The verdict", verdict, PEACH)

        bottom = ctk.CTkFrame(body, fg_color=BG)
        bottom.pack(fill="x")
        bottom.grid_columnconfigure((0, 1), weight=1, uniform="b")
        latest = data[data["year"] == end]
        chart(bottom, "Monthly temperature (°C)", MONTHS,
              [(str(end), month_temp(latest), ORANGE), ("Average", month_temp(data), PURPLE)],
              bars=True).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        half = (start + end) // 2
        if start < end:
            chart(bottom, "Rainfall comparison (mm)", MONTHS,
                  [(f"{start}–{half}", month_rain(data[data["year"] <= half]), BLUE),
                   (f"{half + 1}–{end}", month_rain(data[data["year"] > half]), PURPLE)],
                  bars=True).grid(row=0, column=1, sticky="ew", padx=(5, 0))


def birthday():
    entry = ctk.CTkEntry(body, placeholder_text="YYYY-MM-DD", width=220)
    entry.pack(pady=(40, 10))
    result = ctk.CTkLabel(body, text="Enter your date of birth", font=font(20), text_color=INK)

    def search():
        day = df[df["date"].dt.strftime("%Y-%m-%d") == entry.get().strip()]
        if day.empty:
            result.configure(text=f"No data. Use YYYY-MM-DD, {YEARS[0]} to {YEARS[-1]}.")
            return
        r = day.iloc[0]
        result.configure(text=f"Max temperature: {r['max_temp']} °C\nFelt like: {r['feels_like']} °C\n"
                              f"Humidity: {r['humidity']}%\nRain: {r['rain']} mm")

    ctk.CTkButton(body, text="Show weather", fg_color=PURPLE, command=search).pack()
    result.pack(pady=30)


def open_page(name):
    for n, b in buttons.items():
        b.configure(fg_color=PURPLE if n == name else SIDE, text_color="white" if n == name else INK)
    current.set(name)
    show(name)


side = ctk.CTkFrame(app, width=200, fg_color=SIDE, corner_radius=0)
side.pack(side="left", fill="y")
ctk.CTkLabel(side, text="Karachi", font=font(28, True, "Georgia"), text_color=INK).pack(padx=30, pady=(24, 0))
ctk.CTkLabel(side, text="Climate Intelligence", font=font(14, True), text_color=ORANGE).pack(pady=(0, 24))
current = ctk.StringVar(value="Dashboard")
buttons = {}
for name in ("Dashboard", "Temperature", "Rainfall", "Heat trends", "Birthday weather", "About"):
    buttons[name] = ctk.CTkButton(side, text=name, anchor="w", height=40, corner_radius=12,
                                  hover_color="#b7a6e6", command=lambda n=name: open_page(n))
    buttons[name].pack(fill="x", padx=12, pady=3)

top = ctk.CTkFrame(app, fg_color=BG)
top.pack(fill="x", padx=15, pady=8)
menu = dict(values=YEARS, width=90, fg_color=PURPLE, button_color=INK,
            command=lambda _: show(current.get()))
end_box = ctk.CTkOptionMenu(top, **menu)
end_box.set(YEARS[-1])
end_box.pack(side="right")
ctk.CTkLabel(top, text="to", text_color=INK).pack(side="right", padx=8)
start_box = ctk.CTkOptionMenu(top, **menu)
start_box.set(YEARS[0])
start_box.pack(side="right")

body = ctk.CTkScrollableFrame(app, fg_color=BG)
body.pack(fill="both", expand=True, padx=8, pady=(0, 8))
open_page("Dashboard")
app.after(200, lambda: app.state("zoomed") if os.name == "nt" else None)
app.mainloop()
