import streamlit as st
import zipfile
import io
import os
from PyPDF2 import PdfReader, PdfWriter
from deep_translator import GoogleTranslator
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

st.set_page_config(page_title="Traductor de Reglas de Slots", layout="wide")
st.title("📜 Traductor de Reglas de Tragamonedas (PDF en ZIP)")

# Subir ZIP
uploaded_zip = st.file_uploader("Subí un ZIP con los PDFs de reglas", type=["zip"])

if uploaded_zip:
    with zipfile.ZipFile(uploaded_zip, 'r') as zip_ref:
        file_list = [f for f in zip_ref.namelist() if f.lower().endswith(".pdf")]

        if not file_list:
            st.error("El ZIP no contiene PDFs.")
        else:
            output_zip_buffer = io.BytesIO()
            with zipfile.ZipFile(output_zip_buffer, "w") as out_zip:
                for pdf_filename in file_list:
                    # Leer PDF
                    pdf_bytes = zip_ref.read(pdf_filename)
                    pdf_stream = io.BytesIO(pdf_bytes)
                    reader = PdfReader(pdf_stream)

                    # Traductor
                    translated_writer = PdfWriter()
                    translator = GoogleTranslator(source='auto', target='es')

                    for page in reader.pages:
                        text = page.extract_text()
                        if text:
                            translated_text = translator.translate(text)
                        else:
                            translated_text = ""

                        # Crear página traducida
                        page_buffer = io.BytesIO()
                        c = canvas.Canvas(page_buffer, pagesize=A4)
                        c.setFont("Helvetica", 10)
                        y = 800
                        for line in translated_text.split("\n"):
                            c.drawString(50, y, line)
                            y -= 12
                            if y < 50:  # evitar salir de página
                                c.showPage()
                                c.setFont("Helvetica", 10)
                                y = 800
                        c.save()

                        page_buffer.seek(0)
                        translated_reader = PdfReader(page_buffer)
                        translated_writer.add_page(translated_reader.pages[0])

                    # Guardar PDF traducido en ZIP
                    translated_pdf_bytes = io.BytesIO()
                    translated_writer.write(translated_pdf_bytes)
                    translated_pdf_bytes.seek(0)

                    out_zip.writestr(f"{os.path.splitext(pdf_filename)[0]}_traducido.pdf", translated_pdf_bytes.read())

            output_zip_buffer.seek(0)
            st.success("✅ Traducción completada")
            st.download_button(
                label="⬇️ Descargar ZIP con PDFs traducidos",
                data=output_zip_buffer,
                file_name="pdfs_traducidos.zip",
                mime="application/zip"
            )
