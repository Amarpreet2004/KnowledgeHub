"""Generate the printable presentation guide. Requires reportlab."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "KnowledgeHub_Guide.pdf"
WIDTH, HEIGHT = A4
INK = colors.HexColor("#163249")
TEAL = colors.HexColor("#126b73")
MUTED = colors.HexColor("#50677a")
PALE = colors.HexColor("#edf5f6")
LINE = colors.HexColor("#d8e4e9")

PAGES = [
    ("01", "Project overview", "A practical workspace for preliminary motor-claims assessment.", [
        ("Problem", "An officer must reconcile claim facts, policy schedules, procedures and estimates. Evidence is scattered across structured records and documents."),
        ("Objective", "Bring those sources together in a traceable draft, help staff research policy wording, and preserve a human review checkpoint."),
        ("Business use cases", "An officer prepares a report. A reviewer inspects the evidence and records a decision. Staff ask source-grounded questions and track saved reports."),
        ("Scope", "The supplied records and policy wording are synthetic. Estimates are indicative and the system does not authorise repairs or settle claims."),
    ], ["Officer", "Assessment", "Reviewer"]),
    ("02", "System architecture", "Follow the application services and their named dependencies.", [
        ("Interface and API", "The browser workspace provides responsive forms and navigation. FastAPI serves the interface and exposes claim, review, tracking and chat routes."),
        ("Services", "Python tools apply explicit training rules. LangGraph coordinates the supervisor, policy specialist, evidence specialist and review interrupt."),
        ("Persistence", "JSON files hold claims and rules. Chroma stores embedded chunks and metadata. SQLite stores review events and LangGraph checkpoints. BM25 builds a lexical retriever from authorised chunks."),
        ("Identity boundary", "A trusted gateway must authenticate users and inject verified identity headers. Local role switching is for development."),
    ], ["HTML/CSS/JS", "FastAPI", "LangGraph", "RAG service"]),
    ("03", "Document ingestion", "Turn registered source pages into searchable chunks.", [
        ("Extract", "pypdf reads text from registered PDFs. The loader retains document ID, source type, access level and one-based page numbers. Scanned pages require OCR first."),
        ("Split", "LangChain recursively splits text into overlapping chunks. Defaults are 900 characters and 150 characters of overlap. Stable SHA-256 IDs support upserts."),
        ("Embed and index", "Gemini produces embeddings. Chroma persists vectors and metadata. Use the same embedding model for queries and rebuild the index if it changes."),
        ("Data sources", "The canonical corpus includes policies, procedures, historical claims and internal guidelines. TXT mirrors are for inspection. The separate source pack is retained for comparison."),
    ], ["PDF pages", "Chunks", "Embeddings", "Chroma"]),
    ("04", "Retrieval and generation", "Find authorised evidence and verify source quotations.", [
        ("Access control", "The role determines allowed access levels before dense or BM25 retrieval. Unknown roles fail closed."),
        ("Hybrid search", "Dense similarity matches meaning. BM25 matches terms and identifiers. LangChain combines rankings using weighted reciprocal rank fusion."),
        ("Grounded response", "Gemini receives the retrieved excerpts and returns a typed answer with citations. Local checks require cited IDs and quotations to match retrieved chunks."),
        ("Abstention", "When citations cannot be verified, the answer is withheld. Quote matching cannot establish that every inference is supported. Historical cases are examples only."),
    ], ["Question", "Role filter", "Hybrid search", "Answer"]),
    ("05", "Multi-agent workflow", "Coordinate specialist analysis with a mandatory review checkpoint.", [
        ("Deterministic tools", "Load the claim, check policy dates and training coverage rules, and calculate an indicative estimate from the rate card when supported."),
        ("Supervisor", "The model returns a typed routing decision. The graph requires both policy and evidence specialists. A model failure selects both."),
        ("Specialists", "The policy specialist interprets retrieved policy excerpts. The evidence specialist calculates the checklist and interprets procedure excerpts. Failures require review."),
        ("Coordinator", "The coordinator recommends human review or a request for more information. The graph pauses until a reviewer resumes the thread."),
    ], ["Claim checks", "Supervisor", "Specialists", "Review"]),
    ("06", "Business rules", "Keep repeatable calculations separate from model interpretation.", [
        ("Coverage", "Check the incident against the policy period and cancellation date. Apply the training rules for policy type and damage category. Ambiguous cases require review."),
        ("Evidence", "Compare required evidence groups with recorded items. Recognised photo aliases can satisfy the general photo group. Explicit missing items remain visible."),
        ("Estimate", "Add parts and labour costs, apply the severity multiplier and calculate tax. The result is an indicative training estimate in INR."),
        ("Human decision", "The officer submits a saved draft. The reviewer approves the assessment, overrides it with a reason, or requests more information. SQLite records the decision."),
    ], ["Policy", "Evidence", "Estimate", "Draft"]),
    ("07", "Technology choices", "Explain the purpose and trade-off of each component.", [
        ("HTML/CSS/JS and FastAPI", "Native browser technologies provide responsive interaction without a frontend build step. FastAPI serves the workspace and documents its typed routes."),
        ("LangChain and LangGraph", "LangChain composes prompts, tools and retrievers. LangGraph makes state transitions and review interrupts explicit. Both add framework dependencies."),
        ("Gemini and Chroma", "Gemini supplies chat and embedding models. Chroma provides local persistent vector search. Provider usage costs and data handling require review."),
        ("SQLite and BM25", "SQLite is simple for local review records and checkpoints. BM25 adds lexical matching without model calls. Shared deployments need a more robust storage design."),
    ], ["Interface", "Orchestration", "Retrieval", "Persistence"]),
    ("08", "Demonstration", "Walk through a standard case and a missing-evidence case.", [
        ("Standard case", "Load CLM-1004 in the officer workspace. Run the assessment and inspect coverage, evidence and the estimate. Submit the draft for review."),
        ("Reviewer handoff", "Switch to the reviewer workspace in local mode. Inspect the pending report and record a decision. Open tracking to see the saved event."),
        ("Missing evidence", "Load CLM-1003 and explain the missing photograph requirement. The coordinator recommends requesting information. The reviewer still decides."),
        ("Research", "Ask the knowledge assistant about policy wording. Open the source quotations and explain how access filtering and citation checks work."),
    ], ["CLM-1004", "Draft", "Queue", "Decision"]),
    ("09", "Validation and limits", "Describe what was checked and what remains before deployment.", [
        ("Evaluation", "Validate data and cross-references. Run tool tests, retrieval metrics, generation checks and agent scenarios. Model-backed runs require a configured key and index."),
        ("Operational limits", "Chat memory is process-local. The tracking list is shared by both roles. SQLite and local Chroma suit a prototype. Scanned PDFs need OCR."),
        ("Production needs", "Add verified identity, record-level access, secret management, monitoring, privacy controls and an approved policy-rule review process."),
        ("Interview prompt", "Explain how a missing citation, unavailable model or incomplete evidence changes the outcome. Review notes in the repository distinguish observed findings from practice scenarios."),
    ], ["Validate", "Evaluate", "Review", "Deploy"]),
    ("10", "People and features", "Explain the application from each person's perspective.", [
        ("Claims officer", "Look up a claim, run the assessment, inspect the coverage, evidence and estimate, then submit the saved draft."),
        ("Claims reviewer", "Open the pending queue, inspect findings and record a decision. An override requires a reason. Tracking shows saved decisions."),
        ("Knowledge researcher", "Either role can ask source-grounded questions, inspect quotations, ask follow-ups and clear chat. Access depends on the role."),
        ("Developer or operator", "Validate datasets, ingest documents, run evaluations and configure the service. There is no administrator workspace."),
    ], ["Officer", "Reviewer", "Researcher", "Operator"]),
    ("11", "Case studies 1 to 4", "Use the claim IDs in the officer workspace.", [
        ("CLM-1004 / Collision", "Inspect the active policy and estimate, then submit the draft. The training result is needs_review with human_review."),
        ("CLM-1003 / Photographs", "Inspect missing photographs. The training result is needs_review with request_more_information."),
        ("CLM-1005 / Policy period", "Compare the incident date with the policy period. The training result is not_covered with human_review."),
        ("CLM-1002 / Third-party only", "Inspect the own-vehicle damage rule. The training result is not_covered with human_review."),
    ], ["Load claim", "Run checks", "Inspect", "Review"]),
    ("12", "Case studies 5 to 8", "Inspect the reason for each training recommendation.", [
        ("CLM-1008 / Theft", "Police-report and keys information are missing. The recommendation is request_more_information."),
        ("CLM-1007 / Cancellation", "The cancellation date precedes the incident. The training result is not_covered with human_review."),
        ("CLM-1009 / Mechanical failure", "The standalone breakdown rule returns not_covered with human_review."),
        ("CLM-1010 / Fire", "Authority report and inspection findings are missing. The recommendation is request_more_information."),
    ], ["Load claim", "Check rules", "Evidence", "Review"]),
    ("13", "Reproduce the cases", "Separate offline checks from live model demonstrations.", [
        ("Offline runner", "Run python scripts/run_case_studies.py from the project root. It uses a temporary database and disables the model key."),
        ("Verified behaviour", "Eight cases check coverage, routing, specialist fallback and the review interrupt. The collision case also submits and records a reviewer decision."),
        ("Additional checks", "Run python -m unittest discover -s tests -v for navigation, role scopes, quote checks, PDF ingestion and review handoff."),
        ("Live demonstration", "Configure the private key and ingest documents before testing real model responses. Offline checks cannot establish live retrieval quality."),
    ], ["Run cases", "Read results", "Run tests", "Live checks"]),
]


def draw_paragraph(pdf, text, x, top, width, size=13, color=INK, leading=20):
    style = ParagraphStyle("body", fontName="Helvetica", fontSize=size,
                           leading=leading, textColor=color, alignment=TA_LEFT)
    paragraph = Paragraph(escape(text), style)
    _, height = paragraph.wrap(width, HEIGHT)
    paragraph.drawOn(pdf, x, top - height)
    return top - height


def draw_flow(pdf, steps, top):
    margin, gap = 44, 15
    box_width = (WIDTH - 2 * margin - gap * (len(steps) - 1)) / len(steps)
    for index, step in enumerate(steps):
        x = margin + index * (box_width + gap)
        pdf.setFillColor(PALE)
        pdf.setStrokeColor(LINE)
        pdf.roundRect(x, top - 52, box_width, 52, 9, fill=1, stroke=1)
        pdf.setFillColor(TEAL)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawCentredString(x + box_width / 2, top - 30, step)
        if index < len(steps) - 1:
            pdf.setStrokeColor(TEAL)
            pdf.line(x + box_width + 3, top - 26, x + box_width + gap - 3, top - 26)
            pdf.line(x + box_width + gap - 6, top - 23, x + box_width + gap - 3, top - 26)
            pdf.line(x + box_width + gap - 6, top - 29, x + box_width + gap - 3, top - 26)


def draw_specialists(pdf, top):
    """Draw the policy and evidence branches that converge on review."""
    boxes = [
        (44, top - 28, 100, "Claim checks"),
        (162, top - 28, 100, "Supervisor"),
        (280, top - 9, 110, "Policy specialist"),
        (280, top - 47, 110, "Evidence specialist"),
        (408, top - 28, 140, "Review checkpoint"),
    ]
    pdf.setStrokeColor(TEAL)
    for start, end in [((144, top-28),(162, top-28)),
                       ((262, top-28),(280, top-9)),
                       ((262, top-28),(280, top-47)),
                       ((390, top-9),(408, top-28)),
                       ((390, top-47),(408, top-28))]:
        pdf.line(*start, *end)
    for x, y, width, label in boxes:
        pdf.setFillColor(PALE)
        pdf.setStrokeColor(LINE)
        pdf.roundRect(x, y - 14, width, 28, 6, fill=1, stroke=1)
        pdf.setFillColor(TEAL)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawCentredString(x + width / 2, y - 3, label)


def draw_dependencies(pdf, top):
    """Label the actual dependencies used by the application."""
    labels = ["Identity gateway", "SQLite reviews", "JSON records", "Chroma vectors", "Gemini models"]
    gap = 6
    width = (WIDTH - 88 - gap * 4) / 5
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(44, top, "IDENTITY, DATA AND MODEL DEPENDENCIES")
    for index, label in enumerate(labels):
        x = 44 + index * (width + gap)
        pdf.setFillColor(PALE)
        pdf.setStrokeColor(LINE)
        pdf.roundRect(x, top - 34, width, 25, 6, fill=1, stroke=1)
        pdf.setFillColor(TEAL)
        pdf.drawCentredString(x + width / 2, top - 25, label)


def build_guide():
    pdf = canvas.Canvas(str(OUTPUT), pagesize=A4)
    pdf.setTitle("KnowledgeHub | Claims Assessment Guide")
    for number, title, subtitle, sections, steps in PAGES:
        pdf.setFillColor(TEAL)
        pdf.rect(0, HEIGHT - 10, WIDTH, 10, fill=1, stroke=0)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(44, HEIGHT - 43, "KNOWLEDGEHUB  /  PRESENTATION GUIDE")
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica-Bold", 27)
        pdf.drawString(44, HEIGHT - 86, title)
        draw_paragraph(pdf, subtitle, 44, HEIGHT - 100, WIDTH - 88, 12, MUTED, 17)
        if number == "05":
            draw_specialists(pdf, HEIGHT - 160)
        else:
            draw_flow(pdf, steps, HEIGHT - 151)
        if number == "02":
            # Chat calls RAG directly. Assessment specialists also use it.
            top_line = HEIGHT - 151
            box_width = (WIDTH - 88 - 45) / 4
            api_center = 44 + 15 + 1.5 * box_width
            rag_center = 44 + 45 + 3.5 * box_width
            pdf.setStrokeColor(TEAL)
            pdf.line(api_center, top_line, api_center, top_line + 12)
            pdf.line(api_center, top_line + 12, rag_center, top_line + 12)
            pdf.line(rag_center, top_line + 12, rag_center, top_line)
            draw_dependencies(pdf, HEIGHT - 222)
        top = HEIGHT - (282 if number == "02" else 235)
        for heading, body in sections:
            pdf.setFillColor(TEAL)
            pdf.setFont("Helvetica-Bold", 15)
            pdf.drawString(44, top, heading)
            top = draw_paragraph(pdf, body, 44, top - 9, WIDTH - 88)
            top -= 35
        if top < 55:
            raise ValueError(f"Content overflow on page {number}")
        pdf.setStrokeColor(LINE)
        pdf.line(44, 43, WIDTH - 44, 43)
        pdf.setFillColor(MUTED)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(44, 28, "Synthetic training project")
        pdf.drawRightString(WIDTH - 44, 28, number)
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    build_guide()
