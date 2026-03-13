from flask import Flask, render_template, request
import os
from datetime import datetime
import logging
import traceback

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
import pyfiglet

app = Flask(__name__, template_folder="templates")

UPLOAD_FOLDER = "recordings"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

console = Console()

# Disable default flask logs
logging.getLogger("werkzeug").setLevel(logging.ERROR)


@app.route("/")
def home():
    try:
        template_path = os.path.join("templates", "article.html")

        if not os.path.exists(template_path):
            console.print("[bold red]Template article.html not found![/bold red]")
            return "Template not found", 404

        return render_template("article.html")

    except Exception as e:
        console.print(f"[bold red]Home error:[/bold red] {str(e)}")
        return "Internal Server Error", 500


@app.route("/upload", methods=["POST"])
def upload():
    try:

        if not request.files:
            return "No file uploaded", 400

        file = None

        if "video" in request.files:
            file = request.files["video"]
        elif "audio" in request.files:
            file = request.files["audio"]

        if file is None or file.filename == "":
            return "Empty file", 400

        filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".webm"
        save_path = os.path.join(UPLOAD_FOLDER, filename)

        file.save(save_path)

        console.print(
            f"[bold green]✔ File captured[/bold green] → [yellow]{filename}[/yellow]"
        )

        return "ok"

    except Exception:
        error = traceback.format_exc()
        console.print(f"[bold red]Upload error[/bold red]\n{error}")
        return "Upload failed", 500


def stormbuster_ui():

    banner = pyfiglet.figlet_format("CAM BUSTER")
    console.print(f"[bold red]{banner}[/bold red]")

    console.print(
        Panel.fit(
            "[bold green]System Ready[/bold green]\n"
            "[cyan]Local Server :[/cyan] http://127.0.0.1:5000\n"
            "[cyan]Network Access :[/cyan] http://0.0.0.0:5000\n"
            "[magenta]Mode :[/magenta] Video Monitoring\n"
            f"[cyan]Upload folder :[/cyan] {os.path.abspath(UPLOAD_FOLDER)}",
            title="[yellow]CAM BUSTER ENGINE[/yellow]",
            border_style="bright_blue",
        )
    )

    table = Table(title="CAM BUSTER TOOL INFO", box=box.DOUBLE)

    table.add_column("Component", style="red", justify="center")
    table.add_column("Status", style="green", justify="center")

    table.add_row("Framework", "Flask ✓")
    table.add_row("Video Capture", "Active ✓")
    table.add_row("Storage", f"{UPLOAD_FOLDER} ✓")
    table.add_row("Templates", "Loaded ✓")
    table.add_row("System", "Online ✓")

    console.print(table)

    console.print(
        Panel(
            "[bold red]Video monitoring active ✓[/bold red]",
            border_style="red",
        )
    )


if __name__ == "__main__":

    if not os.path.exists("templates"):
        console.print(
            "[bold red]✘ Create 'templates' folder and put article.html inside![/bold red]"
        )
        exit()

    stormbuster_ui()

    # disable reloader to prevent multiple runs
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)