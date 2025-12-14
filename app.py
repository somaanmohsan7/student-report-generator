from flask import Flask, render_template, request, send_file
import pandas as pd
from reportlab.pdfgen import canvas
from PyPDF2 import PdfReader, PdfWriter
import os
import zipfile

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output_reports"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["excel"]
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        df = pd.read_excel(filepath)
        template_reader = PdfReader("template.pdf")

        for i, row in df.iterrows():
            overlay = f"temp_{i}.pdf"
            c = canvas.Canvas(overlay, pagesize=(595, 842))

            c.drawString(532, 672, str(row["Registration Date"]))
            c.drawString(260, 685, str(row["Name"]))
            c.drawString(400, 720, str(row["Month"]))

            c.drawString(127, 424, str(row["Punctuality"]))
            c.drawString(217, 424, str(row["Performance"]))
            c.drawString(290, 424, str(row["Behavior"]))
            c.drawString(220, 180, str(row["Skills Learnt"]))
            c.drawString(475, 450, str(row["Tasks Completed"]))

            c.save()

            writer = PdfWriter()
            page = template_reader.pages[0]
            page.merge_page(PdfReader(overlay).pages[0])
            writer.add_page(page)

            with open(f"{OUTPUT_FOLDER}/{row['Name']}.pdf", "wb") as f:
                writer.write(f)

            os.remove(overlay)

        zip_path = "reports.zip"
        with zipfile.ZipFile(zip_path, "w") as zipf:
            for file in os.listdir(OUTPUT_FOLDER):
                zipf.write(os.path.join(OUTPUT_FOLDER, file))

        return send_file(zip_path, as_attachment=True)

    return render_template("index.html")

if __name__ == "__main__":
    app.run()

