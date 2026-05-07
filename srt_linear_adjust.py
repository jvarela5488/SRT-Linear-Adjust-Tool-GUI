import re
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox


# =========================================================
# REGEX
# =========================================================

TIME_PATTERN = re.compile(
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})"
)

BLOCK_PATTERN = re.compile(
    r"(\d+)\s*\n"
    r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\s*\n"
    r"(.*?)(?=\n{2,}|\Z)",
    re.DOTALL
)


# =========================================================
# TIME FUNCTIONS
# =========================================================

def time_to_ms(t: str) -> int:
    m = TIME_PATTERN.match(t)

    if not m:
        raise ValueError(f"Invalid timestamp: {t}")

    hh, mm, ss, ms = map(int, m.groups())

    return (
        hh * 3600000
        + mm * 60000
        + ss * 1000
        + ms
    )


def ms_to_time(ms: int) -> str:
    ms = max(0, ms)

    hh = ms // 3600000
    ms %= 3600000

    mm = ms // 60000
    ms %= 60000

    ss = ms // 1000
    ms %= 1000

    return f"{hh:02}:{mm:02}:{ss:02},{ms:03}"


def transform_time(ms: int, scale: float, offset_ms: int) -> int:
    return int(round(ms * scale + offset_ms))


# =========================================================
# SRT PROCESSING
# =========================================================

def process_srt(content: str, scale: float, offset_ms: int) -> str:
    output_blocks = []

    matches = BLOCK_PATTERN.finditer(content)

    for match in matches:
        index = match.group(1)

        start = match.group(2)
        end = match.group(3)

        text = match.group(4).strip()

        start_ms = time_to_ms(start)
        end_ms = time_to_ms(end)

        new_start = transform_time(
            start_ms,
            scale,
            offset_ms
        )

        new_end = transform_time(
            end_ms,
            scale,
            offset_ms
        )

        block = (
            f"{index}\n"
            f"{ms_to_time(new_start)} --> "
            f"{ms_to_time(new_end)}\n"
            f"{text}\n"
        )

        output_blocks.append(block)

    return "\n".join(output_blocks)


# =========================================================
# GUI FUNCTIONS
# =========================================================

def browse_input():
    filename = filedialog.askopenfilename(
        title="Select Input SRT File",
        filetypes=[("SRT Files", "*.srt")]
    )

    if filename:
        input_var.set(filename)


def browse_output():
    filename = filedialog.asksaveasfilename(
        title="Save Output SRT File",
        defaultextension=".srt",
        filetypes=[("SRT Files", "*.srt")]
    )

    if filename:
        output_var.set(filename)


def update_status(message):
    status_var.set(message)
    root.update_idletasks()


def run_processing():
    try:
        input_path = Path(input_var.get())
        output_path = Path(output_var.get())

        if not input_path.exists():
            messagebox.showerror(
                "Error",
                "Input file does not exist."
            )
            return

        if output_path.suffix.lower() != ".srt":
            messagebox.showerror(
                "Error",
                "Output file must end in .srt"
            )
            return

        scale = float(scale_var.get())
        offset_ms = int(offset_var.get())

        update_status("Reading subtitle file...")

        content = input_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        update_status("Adjusting subtitle timings...")

        result = process_srt(
            content,
            scale,
            offset_ms
        )

        update_status("Saving adjusted subtitles...")

        output_path.write_text(
            result,
            encoding="utf-8"
        )

        update_status("Done")

        messagebox.showinfo(
            "Success",
            (
                "Subtitle export completed successfully.\n\n"
                f"Scale: {scale}\n"
                f"Offset: {offset_ms} ms"
            )
        )

    except ValueError:
        messagebox.showerror(
            "Error",
            "Scale must be decimal number and "
            "Offset must be integer."
        )

    except Exception as e:
        messagebox.showerror(
            "Unexpected Error",
            str(e)
        )

        update_status("Error")


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title("SRT Linear Timing Adjuster")
root.geometry("760x420")
root.minsize(760, 420)

# Better Linux padding
PAD_X = 14
PAD_Y = 8

main_frame = tk.Frame(root)
main_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

title = tk.Label(
    main_frame,
    text="SRT Linear Timing Adjuster",
    font=("Helvetica", 18, "bold")
)

title.pack(pady=(0, 20))


# =========================================================
# VARIABLES
# =========================================================

input_var = tk.StringVar()
output_var = tk.StringVar()

scale_var = tk.StringVar(value="1.0")
offset_var = tk.StringVar(value="0")

status_var = tk.StringVar(value="Ready")


# =========================================================
# INPUT
# =========================================================

input_label = tk.Label(
    main_frame,
    text="Input SRT File"
)

input_label.pack(anchor="w")

input_frame = tk.Frame(main_frame)
input_frame.pack(fill="x", pady=(0, PAD_Y))

input_entry = tk.Entry(
    input_frame,
    textvariable=input_var
)

input_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=(0, 10)
)

input_button = tk.Button(
    input_frame,
    text="Browse",
    command=browse_input
)

input_button.pack(side="left")


# =========================================================
# OUTPUT
# =========================================================

output_label = tk.Label(
    main_frame,
    text="Output SRT File"
)

output_label.pack(anchor="w")

output_frame = tk.Frame(main_frame)
output_frame.pack(fill="x", pady=(0, PAD_Y))

output_entry = tk.Entry(
    output_frame,
    textvariable=output_var
)

output_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=(0, 10)
)

output_button = tk.Button(
    output_frame,
    text="Browse",
    command=browse_output
)

output_button.pack(side="left")


# =========================================================
# SCALE
# =========================================================

scale_label = tk.Label(
    main_frame,
    text="Linear Scale Factor"
)

scale_label.pack(anchor="w")

scale_entry = tk.Entry(
    main_frame,
    textvariable=scale_var,
    width=20
)

scale_entry.pack(anchor="w")

scale_help = tk.Label(
    main_frame,
    text="0.98 = faster subtitles | 1.02 = slower subtitles",
    fg="gray"
)

scale_help.pack(anchor="w", pady=(0, PAD_Y))


# =========================================================
# OFFSET
# =========================================================

offset_label = tk.Label(
    main_frame,
    text="Offset (milliseconds)"
)

offset_label.pack(anchor="w")

offset_entry = tk.Entry(
    main_frame,
    textvariable=offset_var,
    width=20
)

offset_entry.pack(anchor="w")

offset_help = tk.Label(
    main_frame,
    text="2000 = +2 sec | -1500 = -1.5 sec",
    fg="gray"
)

offset_help.pack(anchor="w", pady=(0, 20))


# =========================================================
# PROCESS BUTTON
# =========================================================

process_button = tk.Button(
    main_frame,
    text="Process SRT",
    command=run_processing,
    font=("Helvetica", 12, "bold"),
    bg="#4CAF50",
    fg="white",
    padx=20,
    pady=10
)

process_button.pack(pady=10)


# =========================================================
# STATUS BAR
# =========================================================

status_bar = tk.Label(
    root,
    textvariable=status_var,
    bd=1,
    relief="sunken",
    anchor="w"
)

status_bar.pack(
    side="bottom",
    fill="x"
)


# =========================================================
# START
# =========================================================

root.mainloop()
