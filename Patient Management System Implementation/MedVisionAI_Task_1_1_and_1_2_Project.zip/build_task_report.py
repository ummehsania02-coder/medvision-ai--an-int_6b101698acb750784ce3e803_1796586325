"""Build the Task 1.1 and Task 1.2 submission report."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "MedVisionAI_Task_1_1_and_1_2_Report.docx"
TEAL = "247B6B"
INK = "18312D"
MUTED = "5F716C"
PALE = "E8F3EF"
GRID = "D8E5E0"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text, *, bold=False, color=INK, size=9):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(str(text))
    r.bold = bold
    r.font.name = "Aptos"
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_text(cell, header, bold=True, color="FFFFFF", size=8.5)
        shade(cell, TEAL)
    set_repeat_table_header(table.rows[0])
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(values):
            set_cell_text(cells[i], value, size=8.5)
            if row_index % 2 == 1:
                shade(cells[i], "F5F8F7")
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.add_run(text)
    return p


def add_note(doc, label, text):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    shade(cell, PALE)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(label + "  ")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(TEAL)
    p.add_run(text)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def build():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.78)
    section.right_margin = Inches(0.78)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12
    for name, size in (("Title", 27), ("Heading 1", 17), ("Heading 2", 12)):
        style = styles[name]
        style.font.name = "Aptos Display" if name != "Heading 2" else "Aptos"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(TEAL if name != "Title" else INK)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(10 if name != "Title" else 0)
        style.paragraph_format.space_after = Pt(5)

    title = doc.add_paragraph(style="Title")
    title.paragraph_format.space_after = Pt(7)
    title.add_run("MedVision AI")
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    run = subtitle.add_run("Milestone 1  |  Requirements, architecture, and development setup")
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor.from_string(MUTED)

    add_table(doc, ["Project detail", "Description"], [
        ("Project", "MedVision AI: An Intelligent Chest X-Ray Analysis and Clinical Reporting System"),
        ("Milestone", "M1 - Project Planning and Environment Setup"),
        ("Tasks covered", "Task 1.1 - Development Environment Configuration; Task 1.2 - Requirements Analysis and Technical Architecture"),
        ("Local profile", "Windows development, Python 3.11 or newer, Node.js 24 LTS, SQLite, and CPU inference"),
    ], [1.45, 5.65])

    doc.add_heading("Executive summary", level=1)
    doc.add_paragraph(
        "MedVision AI is planned as a clinician-facing workspace for chest X-ray review. "
        "Milestone 1 establishes the requirements, system boundaries, and a repeatable local development environment. "
        "The scaffold separates a React and TypeScript user interface from a FastAPI service, with a lazy-loaded "
        "TorchXRayVision DenseNet-121 model, local SQLite persistence, and a configurable generative-AI integration. "
        "Model scores and generated text remain decision-support outputs and require qualified professional review."
    )

    doc.add_heading("Task 1.1 - Development Environment Configuration", level=1)
    doc.add_paragraph(
        "The local setup uses Windows PowerShell and keeps application dependencies inside a backend virtual environment "
        "and the frontend package manager. Python 3.12 is recommended; Python 3.11 or newer is accepted. Node.js 24 LTS "
        "provides the runtime for the Vite-based React frontend. SQLite is the default local database."
    )
    add_table(doc, ["Area", "Configuration", "Purpose"], [
        ("Operating system", "Windows 10/11, 64-bit", "Local development and PowerShell setup scripts."),
        ("Backend runtime", "Python 3.11+ (3.12 recommended), FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2", "API foundation, validation, and later persistence workflows."),
        ("Image model", "PyTorch, TorchXRayVision DenseNet-121, densenet121-res224-all", "CPU-capable baseline model; weights are cached locally when fetched."),
        ("Frontend runtime", "Node.js 24 LTS, React 18, TypeScript, Vite 6", "Development server and production frontend build."),
        ("Local configuration", ".env copied from .env.example; SQLite file; ignored model cache", "Keep credentials and local data out of version control."),
        ("Generative AI", "Google GenAI SDK configuration; Gemini model name in environment", "Placeholder integration settings; a user-provided API key is required for live calls."),
    ], [1.15, 2.9, 3.05])

    doc.add_heading("Setup sequence", level=2)
    for item in [
        "Install Python 3.11 or newer and Node.js 24 LTS with npm, then confirm the runtimes in PowerShell.",
        "Run setup.ps1 to create backend/.venv, install backend requirements, and install frontend packages.",
        "Copy .env.example to .env for local settings. Keep real credentials, databases, images, and model cache files untracked.",
        "Optionally run setup.ps1 -DownloadModelWeights to fetch DenseNet-121 weights into the local model cache.",
        "Run start.ps1 to launch the FastAPI health service and the Vite development server.",
    ]:
        add_bullet(doc, item)
    add_note(doc, "Milestone boundary", "This setup provides a runnable health endpoint and frontend foundation. It does not implement patient management, diagnostic workflows, report generation, or clinical chat; those belong to later tasks.")

    doc.add_heading("Task 1.2 - Requirements Analysis", level=1)
    doc.add_heading("Project context and objectives", level=2)
    doc.add_paragraph(
        "Radiology teams may need to review large image volumes, maintain consistent reporting, locate patient history "
        "across separate records, and identify urgent examinations promptly. MedVision AI aims to bring patient records, "
        "X-ray analysis, reporting, triage, clinical chat, and longitudinal comparison into one application."
    )
    for item in [
        "Connect the image-analysis model, generative-AI service, FastAPI backend, and React/TypeScript frontend.",
        "Standardize chest X-ray inputs for DenseNet-121 inference and present model scores with review context.",
        "Support triage, Grad-CAM visualizations, editable report drafts, and radiologist review/sign-off.",
        "Associate patients, examinations, images, analysis results, reports, and follow-up comparisons in one workflow.",
    ]:
        add_bullet(doc, item)

    doc.add_heading("Functional requirements", level=2)
    frs = [
        ("FR-01", "Provide user login and registration with role-aware access."),
        ("FR-02", "Register and search patients and display patient profiles and history."),
        ("FR-03", "Accept PNG, JPG, or JPEG chest X-rays up to 15 MB."),
        ("FR-04", "Validate and preprocess uploaded images before model inference."),
        ("FR-05", "Return prediction scores for the configured thoracic pathology labels."),
        ("FR-06", "Display model attention visualizations using Grad-CAM."),
        ("FR-07", "Draft, edit, review, sign off, and export structured reports as PDF."),
        ("FR-08", "Provide a context-aware clinical chat interface grounded in selected records."),
        ("FR-09", "Organize examinations into Urgent, Priority, and Routine triage categories."),
        ("FR-10", "Compare baseline and follow-up scans side by side with score changes."),
        ("FR-11", "Provide analytics, user-profile, administration, and audit functions."),
    ]
    add_table(doc, ["ID", "Requirement"], frs, [0.8, 6.3])

    doc.add_heading("Non-functional requirements", level=2)
    add_table(doc, ["Quality area", "Requirement"], [
        ("Security", "JWT bearer authentication and role-based access control; credentials stay outside source control."),
        ("Maintainability", "Separate frontend, backend API, model pipeline, persistence, and file storage responsibilities."),
        ("Usability", "Provide dedicated patient, imaging, reporting, triage, and comparison workflows."),
        ("Data management", "Use SQLite locally and PostgreSQL for production or Cloud SQL deployment."),
        ("Deployment", "Plan for Docker/Compose and Google Cloud Run; deployment configuration is outside this local M1 scaffold."),
        ("Clinical safety", "Require qualified professional review of predictions, attention maps, triage, and drafted reports."),
    ], [1.3, 5.8])

    doc.add_heading("Task 1.2 - Technical Architecture", level=1)
    doc.add_paragraph(
        "The React client sends authenticated requests and image uploads to FastAPI. The API validates input, coordinates "
        "application services, and reads or writes patient and examination records. The computer-vision pipeline preprocesses "
        "images and runs DenseNet-121. A configured language-model service may use structured results and patient context "
        "to draft explanations and reports. Persistent records use SQLite locally or PostgreSQL in deployment; image files "
        "can be stored locally or in optional cloud storage. A clinician reviews and signs off outputs."
    )
    add_table(doc, ["Layer", "Technology", "Responsibility"], [
        ("Frontend", "React 18, TypeScript, Tailwind CSS, Vite, Axios, React Router, Recharts, Lucide", "Navigation, forms, visualizations, image review, and API communication."),
        ("Backend API", "Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn", "Request validation, authentication, application workflows, and service coordination."),
        ("Computer vision", "PyTorch, TorchXRayVision DenseNet-121, 224-pixel preprocessing, Grad-CAM", "Image classification, confidence display, and model-attention visualization."),
        ("Generative AI", "Google GenAI SDK; Gemini or Vertex AI configuration", "Grounded report drafting and language assistance; credentials are environment-provided."),
        ("Persistence", "SQLite locally; PostgreSQL/Cloud SQL for deployment", "Patient, examination, result, and report records."),
        ("File storage and hosting", "Local files; optional Google Cloud Storage; Docker/Compose; Cloud Run", "Image/report files and deployment target."),
    ], [1.2, 2.7, 3.2])

    doc.add_heading("Request and review flow", level=2)
    add_table(doc, ["Stage", "Flow"], [
        ("1. User interface", "A user signs in, selects a patient, and uploads a chest X-ray."),
        ("2. Backend", "FastAPI validates the request and coordinates the application services."),
        ("3. Image model", "Preprocessing standardizes the image; DenseNet-121 returns configured scores and Grad-CAM may provide an attention map."),
        ("4. Clinical support", "The configured language service uses available results and context to assist triage and draft reporting."),
        ("5. Persistence", "Application records use SQLite or PostgreSQL; image files use local or optional cloud storage."),
        ("6. Professional review", "A qualified healthcare professional reviews, edits, and signs off on clinical outputs."),
    ], [1.3, 5.8])

    doc.add_heading("Model configuration and limitations", level=2)
    doc.add_paragraph(
        "The configured weights are densenet121-res224-all. The project selects eight labels from the model outputs: "
        "Atelectasis, Cardiomegaly, Consolidation, Edema, Pleural Effusion, Pneumonia, Pneumothorax, and Lung Opacity. "
        "The supplied project description specifies a 0.50 threshold for each selected label. Images are converted to "
        "grayscale, center-cropped to a square, resized to 224 × 224 with bilinear interpolation, and normalized to [-1024, 1024]."
    )
    add_note(doc, "Interpretation limit", "Scores are not calibrated for every scanner or patient population. Grad-CAM highlights image regions that influenced the model and is not a clinically validated lesion-localization method. These outputs are not diagnoses and must not replace professional judgment.")

    doc.add_heading("Source material and configuration decisions", level=1)
    doc.add_paragraph(
        "This report uses the supplied Task 1.2 requirements and architecture document as its requirements source. "
        "The Task 2.1 and Task 2.2 archives contain selected task-wise reference files and state that they are not standalone "
        "applications. Therefore, the M1 workspace is a fresh minimal scaffold and does not claim to reproduce the missing full source project. "
        "The broader project brief mentions Llama-3 through Groq, while the Task 1.2 architecture document names Google GenAI with Gemini or Vertex AI. "
        "This milestone scaffold follows the Task 1.2 architecture; the provider choice should be reconciled before generative-AI implementation."
    )
    add_table(doc, ["Decision", "M1 configuration"], [
        ("Local database", "SQLite; production database remains PostgreSQL/Cloud SQL."),
        ("Inference device", "CPU baseline because no GPU configuration was supplied."),
        ("Language model", "Google GenAI/Gemini configuration follows the Task 1.2 architecture document; the broader brief also names Groq/Llama-3, so the provider should be reconciled before Milestone 4. Live credentials remain unset."),
        ("Clinical data", "No real patient data is included in the scaffold or used for setup validation."),
    ], [1.6, 5.5])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
