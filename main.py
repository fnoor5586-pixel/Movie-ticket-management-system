import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, ImageTk, ImageDraw
from database import (
    create_table,
    save_booking,
    get_bookings,
    get_booking_seats,
    get_booked_seats,
    cancel_booking
)
create_table()
BASE_DIR = Path(__file__).resolve().parent
POSTER_DIR = BASE_DIR / "posters"
POSTER_DIR.mkdir(exist_ok=True)
BG = "#101827"
PANEL = "#1B293B"
CARD = "#223248"
ACCENT = "#E5A93D"
WHITE = "#F4F6FA"
MUTED = "#AAB6C5"
GREEN = "#25A56A"
RED = "#D94C58"
GREY = "#667386"
BLUE = "#3978C6"
FONT = "Segoe UI"
movies = [
    {
        "name": "Avengers",
        "genre": "Action / Adventure",
        "time": "12:00 PM",
        "price": 500,
        "poster": "avengers.jpg",
        "url": "https://artofthemovies.co.uk/cdn/shop/files/IMG_0410-1_15f1fdf3-31e8-4544-bbe0-e0befb8ece83_1024x1024%402x.jpg?v=1713453949"
    },
    {
        "name": "Avatar",
        "genre": "Sci-Fi / Fantasy",
        "time": "03:00 PM",
        "price": 600,
        "poster": "avatar.jpg",
        "url": "https://m.media-amazon.com/images/M/MV5BZDA0OGQxNTItMDZkMC00N2UyLTg3MzMtYTJmNjg3Nzk5MzRiXkEyXkFqcGdeQXVyMjUzOTY1NTc%40._V1_FMjpg_UY2902_.jpg"
    },
    {
        "name": "Frozen",
        "genre": "Animation / Family",
        "time": "06:00 PM",
        "price": 400,
        "poster": "frozen.jpg",
        "url": "https://image.tmdb.org/t/p/original/7dWkcDmttONPCd4DLDPN2vC3GZB.jpg"
    }
]
poster_images = {}
def download_poster(movie):
    path = POSTER_DIR / movie["poster"]
    if path.exists():
        return path
    try:
        request = Request(
            movie["url"],
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urlopen(request, timeout=20) as response:
            path.write_bytes(response.read())
        return path
    except Exception as error:
        print("Poster download failed:", error)
        return None
def load_poster(movie, size=(180, 220)):
    path = download_poster(movie)
    if path:
        try:
            image = Image.open(path).convert("RGB")
            image.thumbnail(size, Image.Resampling.LANCZOS)
            background = Image.new("RGB", size, "#26374D")
            x = (size[0] - image.width) // 2
            y = (size[1] - image.height) // 2
            background.paste(image, (x, y))
            return ImageTk.PhotoImage(background)
        except Exception as error:
            print("Poster loading error:", error)
    fallback = Image.new("RGB", size, "#26374D")
    draw = ImageDraw.Draw(fallback)
    draw.rectangle(
        (8, 8, size[0] - 8, size[1] - 8),
        outline=ACCENT,
        width=3
    )
    draw.text(
        (size[0] // 2, size[1] // 2),
        movie["name"],
        fill="white",
        anchor="mm"
    )
    return ImageTk.PhotoImage(fallback)
root = tk.Tk()
root.title("CineBook | Movie Ticket Booking")
root.geometry("1100x780")
root.minsize(850, 620)
root.resizable(True, True)
root.configure(bg=BG)
def make_label(parent, text, size=11, color=WHITE,
               weight="normal", **kwargs):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, size, weight),
        bg=kwargs.pop("bg", parent.cget("bg")),
        fg=color,
        **kwargs
    )
def make_button(parent, text, command, bg=ACCENT,
                fg="#172033"):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=(FONT, 10, "bold"),
        bg=bg,
        fg=fg,
        activebackground=ACCENT,
        activeforeground="#172033",
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=16,
        pady=10
    )
header = tk.Frame(root, bg=PANEL, height=85)
header.pack(fill="x")
header.pack_propagate(False)
header_left = tk.Frame(header, bg=PANEL)
header_left.pack(side="left", padx=30, pady=13)
make_label(
    header_left, "CINEBOOK", 25, ACCENT, "bold"
).pack(anchor="w")
make_label(
    header_left,
    "MOVIE TICKET BOOKING SYSTEM",
    9, MUTED, "bold"
).pack(anchor="w")
make_label(
    header,
    "YOUR MOVIE. YOUR SEAT. YOUR EXPERIENCE.",
    9, MUTED, "bold"
).pack(side="right", padx=25)
main_area = tk.Frame(root, bg=BG)
main_area.pack(fill="both", expand=True)
main_canvas = tk.Canvas(
    main_area,
    bg=BG,
    highlightthickness=0
)
scrollbar = tk.Scrollbar(
    main_area,
    orient="vertical",
    command=main_canvas.yview,
    width=16
)
main_canvas.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
main_canvas.pack(side="left", fill="both", expand=True)
content = tk.Frame(main_canvas, bg=BG)
content_window = main_canvas.create_window(
    (0, 0),
    window=content,
    anchor="nw"
)
def update_scroll_region(event=None):
    main_canvas.configure(
        scrollregion=main_canvas.bbox("all")
    )
def update_content_width(event):
    main_canvas.itemconfigure(
        content_window,
        width=event.width
    )
content.bind("<Configure>", update_scroll_region)
main_canvas.bind("<Configure>", update_content_width)
def mouse_wheel(event):
    try:
        if event.widget.winfo_toplevel() == root:
            main_canvas.yview_scroll(
                int(-event.delta / 120),
                "units"
            )
    except (tk.TclError, AttributeError):
        pass
    return "break"
def mouse_wheel_linux_up(event):
    try:
        if event.widget.winfo_toplevel() == root:
            main_canvas.yview_scroll(-1, "units")
    except tk.TclError:
        pass
    return "break"
def mouse_wheel_linux_down(event):
    try:
        if event.widget.winfo_toplevel() == root:
            main_canvas.yview_scroll(1, "units")
    except tk.TclError:
        pass
    return "break"
root.bind_all("<MouseWheel>", mouse_wheel, add="+")
root.bind_all("<Button-4>", mouse_wheel_linux_up, add="+")
root.bind_all("<Button-5>", mouse_wheel_linux_down, add="+")
make_label(
    content,
    "Now Showing",
    24, WHITE, "bold"
).pack(anchor="w", padx=30, pady=(25, 4))
make_label(
    content,
    "Discover movies and book your favourite seats.",
    11, MUTED
).pack(anchor="w", padx=30, pady=(0, 20))
def select_seats(movie):
    seat_window = tk.Toplevel(root)
    seat_window.title("Select Seats")
    seat_window.geometry("600x690")
    seat_window.minsize(550, 640)
    seat_window.configure(bg=BG)
    selected_seats = []
    booked_seats = get_booked_seats(
        movie["name"],
        movie["time"]
    )
    make_label(
        seat_window,
        "SELECT YOUR SEATS",
        21, WHITE, "bold"
    ).pack(pady=(20, 5))
    make_label(
        seat_window,
        f"{movie['name']} | {movie['time']}",
        11, ACCENT, "bold"
    ).pack(pady=(0, 15))
    screen_frame = tk.Frame(
        seat_window,
        bg="#DCE4EF",
        height=35
    )
    screen_frame.pack(fill="x", padx=65, pady=(5, 20))
    screen_frame.pack_propagate(False)
    tk.Label(
        screen_frame,
        text="SCREEN",
        font=(FONT, 10, "bold"),
        bg="#DCE4EF",
        fg="#172033"
    ).pack(expand=True)
    seat_frame = tk.Frame(seat_window, bg=BG)
    seat_frame.pack(pady=5)
    selected_label = make_label(
        seat_window,
        "Selected Seats: None",
        11, WHITE, "bold"
    )
    selected_label.pack(pady=(15, 5))
    total_label = make_label(
        seat_window,
        "Total Amount: Rs. 0",
        13, ACCENT, "bold"
    )
    total_label.pack(pady=5)
    def update_selection():
        selected_label.config(
            text="Selected Seats: " +
            (", ".join(selected_seats) if selected_seats else "None")
        )
        total = len(selected_seats) * movie["price"]
        total_label.config(
            text=f"Total Amount: Rs. {total}"
        )
    def toggle_seat(seat, button):
        if seat in booked_seats:
            return
        if seat in selected_seats:
            selected_seats.remove(seat)
            button.config(bg=GREEN)
        else:
            selected_seats.append(seat)
            button.config(bg=RED)
        update_selection()
    for i in range(1, 21):
        seat = f"A{i}"
        if seat in booked_seats:
            color = GREY
            state = "disabled"
        else:
            color = GREEN
            state = "normal"
        seat_button = tk.Button(
            seat_frame,
            text=seat,
            width=8,
            height=2,
            font=(FONT, 10, "bold"),
            bg=color,
            fg=WHITE,
            relief="flat",
            bd=0,
            state=state,
            cursor="hand2"
        )
        seat_button.grid(
            row=(i - 1) // 4,
            column=(i - 1) % 4,
            padx=12,
            pady=9
        )
        seat_button.config(
            command=lambda s=seat, b=seat_button:
            toggle_seat(s, b)
        )
    legend = tk.Frame(seat_window, bg=BG)
    legend.pack(pady=12)
    for color, label in [
        (GREEN, "Available"),
        (RED, "Selected"),
        (GREY, "Booked")
    ]:
        item = tk.Frame(legend, bg=BG)
        item.pack(side="left", padx=9)
        tk.Label(
            item,
            text="  ",
            bg=color,
            width=2
        ).pack(side="left", padx=(0, 5))
        make_label(item, label, 9, MUTED).pack(side="left")
    def confirm_seats():
        if not selected_seats:
            messagebox.showwarning(
                "No Seats Selected",
                "Please select at least one seat.",
                parent=seat_window
            )
            return
        open_customer_window(
            seat_window,
            movie,
            selected_seats.copy()
        )
    make_button(
        seat_window,
        "CONTINUE TO CUSTOMER DETAILS",
        confirm_seats
    ).pack(pady=12)
def open_customer_window(parent, movie, seats):
    customer_window = tk.Toplevel(parent)
    customer_window.title("Customer Details")
    customer_window.geometry("430x430")
    customer_window.resizable(False, False)
    customer_window.configure(bg=BG)
    make_label(
        customer_window,
        "CUSTOMER DETAILS",
        20, WHITE, "bold"
    ).pack(pady=(25, 8))
    make_label(
        customer_window,
        "Enter your details to complete your booking.",
        9, MUTED
    ).pack(pady=(0, 20))
    form = tk.Frame(customer_window, bg=PANEL)
    form.pack(fill="x", padx=30, pady=5)
    make_label(
        form,
        "Customer Name",
        10, WHITE, "bold"
    ).pack(anchor="w", padx=18, pady=(18, 5))
    name_entry = tk.Entry(
        form,
        font=(FONT, 12),
        bg="#F4F6FA",
        fg="#172033",
        relief="flat",
        bd=0
    )
    name_entry.pack(fill="x", padx=18, ipady=9)
    make_label(
        form,
        "Selected Seats",
        10, WHITE, "bold"
    ).pack(anchor="w", padx=18, pady=(15, 5))
    make_label(
        form,
        ", ".join(seats),
        11, ACCENT, "bold"
    ).pack(anchor="w", padx=18)
    total = len(seats) * movie["price"]
    make_label(
        form,
        f"Total Tickets: {len(seats)}",
        10, WHITE
    ).pack(anchor="w", padx=18, pady=(12, 3))
    make_label(
        form,
        f"Total Amount: Rs. {total}",
        13, ACCENT, "bold"
    ).pack(anchor="w", padx=18, pady=(3, 18))
    def finish_booking():
        customer = name_entry.get().strip()
        if not customer:
            messagebox.showwarning(
                "Missing Information",
                "Please enter customer name.",
                parent=customer_window
            )
            name_entry.focus_set()
            return
        booking_id = save_booking(
            customer,
            movie["name"],
            movie["time"],
            len(seats),
            total,
            seats
        )
        if booking_id is None:
            messagebox.showerror(
                "Booking Failed",
                "One or more seats are already booked. "
                "Please select seats again.",
                parent=customer_window
            )
            customer_window.destroy()
            parent.destroy()
            return
        customer_window.destroy()
        parent.destroy()
        show_receipt(
            booking_id,
            customer,
            movie,
            seats,
            total
        )
    make_button(
        customer_window,
        "CONFIRM BOOKING",
        finish_booking,
        bg=GREEN,
        fg=WHITE
    ).pack(pady=18)
    name_entry.focus_set()
def show_receipt(booking_id, customer, movie, seats, total):
    receipt = tk.Toplevel(root)
    receipt.title("CineBook - Booking Confirmation")
    receipt.geometry("440x570")
    receipt.minsize(400, 500)
    receipt.resizable(True, True)
    receipt.configure(bg=BG)
    make_label(
        receipt,
        "CINEBOOK",
        24, ACCENT, "bold"
    ).pack(pady=(12, 2))
    make_label(
        receipt,
        "YOUR BOOKING IS CONFIRMED",
        10, GREEN, "bold"
    ).pack(pady=3)
    card = tk.Frame(
        receipt,
        bg=PANEL,
        highlightbackground="#52647B",
        highlightthickness=1
    )
    card.pack(fill="both", expand=True, padx=35, pady=10)
    make_label(
        card,
        "MOVIE TICKET",
        16, WHITE, "bold"
    ).pack(pady=(12, 3))
    make_label(
        card,
        "BOOKING ID",
        9, MUTED, "bold"
    ).pack(pady=(7, 2))
    make_label(
        card,
        f"#{booking_id:05d}",
        23, ACCENT, "bold"
    ).pack(pady=(0, 8))
    movie_strip = tk.Frame(card, bg=CARD)
    movie_strip.pack(fill="x", padx=16, pady=4)
    make_label(
        movie_strip,
        movie["name"].upper(),
        16, WHITE, "bold"
    ).pack(pady=(8, 3))
    make_label(
        movie_strip,
        movie["time"],
        10, ACCENT, "bold"
    ).pack(pady=(0, 8))
    details = [
        ("CUSTOMER", customer),
        ("SEATS", ", ".join(seats)),
        ("TOTAL TICKETS", str(len(seats))),
        ("PRICE PER SEAT", f"Rs. {movie['price']}")
    ]
    for title, value in details:
        row = tk.Frame(card, bg=PANEL)
        row.pack(fill="x", padx=20, pady=5)
        make_label(
            row,
            title,
            9, MUTED, "bold"
        ).pack(side="left")
        make_label(
            row,
            value,
            10, WHITE, "bold"
        ).pack(side="right")
    tk.Frame(
        card,
        bg="#465971",
        height=1
    ).pack(fill="x", padx=20, pady=8)
    make_label(
        card,
        "TOTAL AMOUNT",
        10, MUTED, "bold"
    ).pack()
    make_label(
        card,
        f"Rs. {total}",
        24, ACCENT, "bold"
    ).pack(pady=(2, 9))
    make_label(
        receipt,
        "Thank you for choosing CineBook!",
        10, WHITE, "bold"
    ).pack(pady=5)
    make_button(
        receipt,
        "CLOSE RECEIPT",
        receipt.destroy
    ).pack(pady=8)
def view_bookings():
    history = tk.Toplevel(root)
    history.title("Booking History")
    history.geometry("850x650")
    history.minsize(650, 450)
    history.configure(bg=BG)
    make_label(
        history,
        "BOOKING HISTORY",
        22, WHITE, "bold"
    ).pack(pady=(20, 5))
    make_label(
        history,
        "All reservations | Latest booking first",
        10, MUTED
    ).pack(pady=(0, 15))
    outer = tk.Frame(history, bg=BG)
    outer.pack(fill="both", expand=True, padx=20, pady=10)
    canvas = tk.Canvas(
        outer,
        bg=BG,
        highlightthickness=0
    )
    history_scrollbar = tk.Scrollbar(
        outer,
        orient="vertical",
        command=canvas.yview
    )
    records_frame = tk.Frame(canvas, bg=BG)
    window_id = canvas.create_window(
        (0, 0),
        window=records_frame,
        anchor="nw"
    )
    records_frame.bind(
        "<Configure>",
        lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )
    canvas.bind(
        "<Configure>",
        lambda event: canvas.itemconfigure(
            window_id,
            width=event.width
        )
    )
    canvas.configure(
        yscrollcommand=history_scrollbar.set
    )
    canvas.pack(side="left", fill="both", expand=True)
    history_scrollbar.pack(side="right", fill="y")
    def history_mouse_wheel(event):
        try:
            if event.widget.winfo_toplevel() == history:
                canvas.yview_scroll(
                    int(-event.delta / 120),
                    "units"
                )
        except tk.TclError:
            pass
        return "break"
    history.bind_all(
        "<MouseWheel>",
        history_mouse_wheel,
        add="+"
    )
    def refresh_history():
        for widget in records_frame.winfo_children():
            widget.destroy()
        records = get_bookings()
        if not records:
            make_label(
                records_frame,
                "No bookings available yet.",
                13, MUTED
            ).pack(pady=40)
            return
        for record in records:
            booking_id = record[0]
            customer = record[1]
            movie = record[2]
            show_time = record[3]
            tickets = record[4]
            total = record[5]
            booking_date = record[6]
            seats = get_booking_seats(booking_id)
            seats_text = (
                ", ".join(seats)
                if seats
                else "Not available"
            )
            card = tk.Frame(
                records_frame,
                bg=CARD,
                highlightbackground="#34465E",
                highlightthickness=1
            )
            card.pack(fill="x", pady=7, padx=5)
            top = tk.Frame(card, bg=CARD)
            top.pack(fill="x", padx=18, pady=(14, 5))
            make_label(
                top,
                f"BOOKING #{booking_id:05d}",
                12, ACCENT, "bold"
            ).pack(side="left")
            make_label(
                top,
                booking_date or "Date not available",
                9, MUTED
            ).pack(side="right")
            details = (
                f"Customer: {customer}\n"
                f"Movie: {movie}  |  Show: {show_time}\n"
                f"Seats: {seats_text}\n"
                f"Tickets: {tickets}  |  Total: Rs. {total}"
            )
            make_label(
                card,
                details,
                10, WHITE,
                justify="left",
                anchor="w"
            ).pack(fill="x", padx=18, pady=(5, 12))
    bottom = tk.Frame(history, bg=BG)
    bottom.pack(fill="x", padx=20, pady=12)
    make_button(
        bottom,
        "REFRESH HISTORY",
        refresh_history,
        bg=BLUE,
        fg=WHITE
    ).pack(side="left")
    make_button(
        bottom,
        "CLOSE",
        history.destroy,
        bg=CARD,
        fg=WHITE
    ).pack(side="right")
    refresh_history()
def cancel_booking_screen():
    window = tk.Toplevel(root)
    window.title("Cancel Booking")
    window.geometry("420x300")
    window.resizable(False, False)
    window.configure(bg=BG)
    make_label(
        window,
        "CANCEL BOOKING",
        20, WHITE, "bold"
    ).pack(pady=(25, 8))
    make_label(
        window,
        "Enter the Booking ID you want to cancel.",
        10, MUTED
    ).pack(pady=5)
    booking_entry = tk.Entry(
        window,
        font=(FONT, 13),
        bg="#F4F6FA",
        fg="#172033",
        relief="flat",
        justify="center"
    )
    booking_entry.pack(
        padx=45,
        fill="x",
        ipady=10,
        pady=18
    )
    def cancel():
        value = booking_entry.get().strip()
        if not value.isdigit():
            messagebox.showerror(
                "Invalid Booking ID",
                "Please enter a valid numeric Booking ID.",
                parent=window
            )
            return
        booking_id = int(value)
        confirm = messagebox.askyesno(
            "Confirm Cancellation",
            f"Are you sure you want to cancel booking #{booking_id}?",
            parent=window
        )
        if not confirm:
            return
        result = cancel_booking(booking_id)
        if result:
            messagebox.showinfo(
                "Booking Cancelled",
                f"Booking #{booking_id} has been cancelled.",
                parent=window
            )
            window.destroy()
        else:
            messagebox.showerror(
                "Booking Not Found",
                "No booking exists with this ID.",
                parent=window
            )
    make_button(
        window,
        "CONFIRM CANCELLATION",
        cancel,
        bg=RED,
        fg=WHITE
    ).pack(pady=5)
    booking_entry.focus_set()
movie_container = tk.Frame(content, bg=BG)
movie_container.pack(fill="x", padx=20)
for movie in movies:
    movie_card = tk.Frame(
        movie_container,
        bg=CARD,
        highlightbackground="#34465E",
        highlightthickness=1
    )
    movie_card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=8,
        pady=5
    )
    poster = load_poster(movie, (180, 220))
    poster_images[movie["name"]] = poster
    poster_label = tk.Label(
        movie_card,
        image=poster,
        bg=CARD,
        bd=0
    )
    poster_label.pack(padx=12, pady=(15, 10))
    details = tk.Frame(movie_card, bg=CARD)
    details.pack(fill="x", padx=15)
    make_label(
        details,
        movie["name"],
        16, WHITE, "bold"
    ).pack(anchor="w")
    make_label(
        details,
        movie["genre"],
        9, MUTED
    ).pack(anchor="w", pady=(3, 9))
    make_label(
        details,
        "Show Time: " + movie["time"],
        10, WHITE
    ).pack(anchor="w", pady=3)
    make_label(
        details,
        f"Ticket Price: Rs. {movie['price']}",
        10, ACCENT, "bold"
    ).pack(anchor="w", pady=3)
    make_button(
        movie_card,
        "BOOK TICKETS",
        lambda m=movie: select_seats(m),
        bg=ACCENT
    ).pack(fill="x", padx=15, pady=15)
info_panel = tk.Frame(content, bg=PANEL)
info_panel.pack(fill="x", padx=30, pady=25)
make_label(
    info_panel,
    "HOW TO BOOK",
    13, ACCENT, "bold"
).pack(anchor="w", padx=20, pady=(15, 7))
make_label(
    info_panel,
    "1. Select a movie       2. Choose available seats",
    10, WHITE
).pack(anchor="w", padx=20, pady=3)
make_label(
    info_panel,
    "3. Enter customer details       4. Confirm your booking",
    10, WHITE
).pack(anchor="w", padx=20, pady=(3, 15))
actions_panel = tk.Frame(content, bg=BG)
actions_panel.pack(fill="x", padx=30, pady=(10, 30))
make_label(
    actions_panel,
    "BOOKING MANAGEMENT",
    13, ACCENT, "bold"
).pack(anchor="w", pady=(0, 12))
button_row = tk.Frame(actions_panel, bg=BG)
button_row.pack(anchor="w")
make_button(
    button_row,
    "VIEW BOOKING HISTORY",
    view_bookings,
    bg=BLUE,
    fg=WHITE
).pack(side="left", padx=(0, 12))
make_button(
    button_row,
    "CANCEL BOOKING",
    cancel_booking_screen,
    bg=RED,
    fg=WHITE
).pack(side="left")
footer = tk.Frame(root, bg=PANEL, height=38)
footer.pack(side="bottom", fill="x")
footer.pack_propagate(False)
make_label(
    footer,
    "CINEBOOK  |  MOVIE TICKET BOOKING SYSTEM",
    9, MUTED, "bold"
).pack(expand=True)
root.mainloop()
