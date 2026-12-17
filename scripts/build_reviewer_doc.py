"""Build the editable KnowledgeHub reviewer guide using python-docx and Pillow."""
from io import BytesIO
from pathlib import Path
import math
import textwrap

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "KnowledgeHub_Reviewer_Guide.docx"
NAVY = "173443"
TEAL = "137A70"
MUTED = "526A77"
FONT_DIR = Path("C:/Windows/Fonts")


def font(size, bold=False):
    path = FONT_DIR / ("segoeuib.ttf" if bold else "segoeui.ttf")
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)


def diagram(rows, links):
    """Rows contain (title, subtitle) pairs. Links connect row and column indices."""
    width, pad, gap, box_h, row_gap = 1540, 36, 34, 112, 54
    height = pad * 2 + len(rows) * box_h + (len(rows) - 1) * row_gap
    image = Image.new("RGB", (width, height), "#f2f7f7")
    draw = ImageDraw.Draw(image)
    boxes = {}
    for r, row in enumerate(rows):
        w = (width - pad * 2 - gap * (len(row) - 1)) / len(row)
        for c, item in enumerate(row):
            x = pad + c * (w + gap)
            y = pad + r * (box_h + row_gap)
            boxes[r, c] = (x, y, x + w, y + box_h)
    def arrow(points):
        draw.line(points, fill="#31897e", width=5, joint="curve")
        x, y = points[-1]
        px, py = points[-2]
        angle = math.atan2(y - py, x - px)
        draw.polygon([(x, y), (x - 15 * math.cos(angle - .5), y - 15 * math.sin(angle - .5)),
                      (x - 15 * math.cos(angle + .5), y - 15 * math.sin(angle + .5))], fill="#31897e")
    for a, b in links:
        x1, y1, x2, y2 = boxes[a]
        u1, v1, u2, v2 = boxes[b]
        if a[0] == b[0]:
            arrow([(x2, (y1+y2)/2), (u1, (v1+v2)/2)])
        else:
            mid = (y2 + v1) / 2
            arrow([((x1+x2)/2, y2), ((x1+x2)/2, mid), ((u1+u2)/2, mid), ((u1+u2)/2, v1)])
    for (r, c), (x1, y1, x2, y2) in boxes.items():
        title, subtitle = rows[r][c]
        fill = ["#ffffff", "#dff1eb", "#e5edf5"][r % 3]
        draw.rounded_rectangle((x1, y1, x2, y2), radius=18, fill=fill, outline="#adc9c8", width=3)
        center = (x1+x2)/2
        draw.text((center, y1+35), title, font=font(29, True), fill="#173443", anchor="mm")
        max_chars = max(15, int((x2-x1)/15))
        lines = textwrap.wrap(subtitle, max_chars)[:2]
        draw.multiline_text((center, y1+76), "\n".join(lines), font=font(21), fill="#526a77",
                            anchor="mm", align="center", spacing=2)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin, sec.bottom_margin = Inches(.72), Inches(.68)
sec.left_margin, sec.right_margin = Inches(.85), Inches(.85)
sec.header_distance, sec.footer_distance = Inches(.32), Inches(.32)
styles = doc.styles
normal = styles["Normal"]
normal.font.name, normal.font.size, normal.font.color.rgb = "Calibri", Pt(12), RGBColor.from_string(NAVY)
normal.paragraph_format.space_after = Pt(8)
normal.paragraph_format.line_spacing = 1.12
for name, size, color in [("Title", 35, "000000"), ("Heading 1", 25, NAVY),
                           ("Heading 2", 15, TEAL), ("Heading 3", 12, NAVY)]:
    style = styles[name]
    style.font.name, style.font.size, style.font.color.rgb = "Calibri", Pt(size), RGBColor.from_string(color)
    style.font.bold = name != "Title"
    style.paragraph_format.space_before = Pt(8)
    style.paragraph_format.space_after = Pt(6)
header = sec.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = header.add_run("KNOWLEDGEHUB   /   REVIEWER GUIDE")
run.font.size, run.font.bold, run.font.color.rgb = Pt(9), True, RGBColor.from_string(TEAL)
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run("KnowledgeHub  |  Project documentation     •     ").font.size = Pt(9)
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)


def p(text, style=None):
    return doc.add_paragraph(text, style=style)


def page(number, title, subtitle=None):
    if number != 1:
        doc.add_page_break()
    q = p(f"{number:02d}  /  KNOWLEDGEHUB")
    q.paragraph_format.space_after = Pt(3)
    q.runs[0].font.size = Pt(9)
    q.runs[0].font.bold = True
    q.runs[0].font.color.rgb = RGBColor.from_string(TEAL)
    heading = doc.add_heading(title, 1 if number != 1 else 0)
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(number))
    start.set(qn("w:name"), f"Section{number}")
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(number))
    heading._p.insert(0, start)
    heading._p.append(end)
    if subtitle:
        q = p(subtitle)
        q.runs[0].italic = True
        q.runs[0].font.color.rgb = RGBColor.from_string(MUTED)


def h(text):
    doc.add_heading(text, 2)


def bullets(items):
    for item in items:
        q = p(item, "List Bullet")
        q.paragraph_format.space_after = Pt(4)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=0, cols=len(headers))
    t.autofit = False
    t.style = "Table Grid"
    if widths is None:
        widths = [6.8 / len(headers)] * len(headers)
    for col, w in zip(t.columns, widths):
        col.width = Inches(w)
    for i, values in enumerate([headers, *rows]):
        row = t.add_row()
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        for cell, value, w in zip(row.cells, values, widths):
            cell.width = Inches(w)
            cell.text = str(value)
            for q in cell.paragraphs:
                q.paragraph_format.space_after = Pt(3)
                q.paragraph_format.space_before = Pt(3)
                q.paragraph_format.line_spacing = 1.03
                for run in q.runs:
                    run.font.size = Pt(10)
                    if i == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor.from_string("FFFFFF")
            if i == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), TEAL)
                cell._tc.get_or_add_tcPr().append(shade)
    p("").paragraph_format.space_after = Pt(1)


def fig(rows, links, caption):
    picture = doc.add_picture(diagram(rows, links), width=Inches(6.8))
    picture._inline.docPr.set("descr", caption)
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = p(caption)
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.runs[0].italic = True
    q.runs[0].font.size = Pt(9)
    q.runs[0].font.color.rgb = RGBColor.from_string(MUTED)
    related = {1: 6, 2: 10, 3: 8, 4: 9, 5: 16, 6: 14, 7: 12,
               8: 13, 9: 14, 10: 15, 11: 16, 12: 17, 13: 21, 14: 26}
    figure_number = int(caption.split()[1])
    jump(q, related[figure_number], "   Related section")


def say(text):
    q = p("Present it this way  •  " + text)
    q.runs[0].italic = True
    q.runs[0].font.color.rgb = RGBColor.from_string(TEAL)


def jump(paragraph, number, label):
    link = OxmlElement("w:hyperlink")
    link.set(qn("w:anchor"), f"Section{number}")
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), TEAL)
    props.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(underline)
    run.append(props)
    text = OxmlElement("w:t")
    text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    text.text = label
    run.append(text)
    link.append(run)
    paragraph._p.append(link)


jump(footer, 2, "   Contents")


def chain(n, row=0):
    return [((row, i), (row, i+1)) for i in range(n-1)]


page(1, "KnowledgeHub Claims Assessment", "Project review and presentation guide")
p("A motor insurance training workspace that combines claim records, policy documents, retrieval augmented generation and a supervised assessment workflow.")
h("Executive summary")
p("KnowledgeHub helps an officer prepare a traceable preliminary assessment and a reviewer record a decision. Deterministic tools calculate rule results and indicative costs. Specialist agents interpret authorised references. The human reviewer remains responsible for the decision.")
fig([[("Claim facts", "Structured records"), ("Assessment", "Rules and specialists"), ("Human review", "Recorded decision")]],
    chain(3), "Figure 1  The central claim assessment journey")
p("This guide covers the business case, requirements, architecture, implementation, RAG pipeline, operational limits and demonstration scenarios. The supplied records and policy wording are synthetic. The application does not settle claims or authorise repairs.")
say("Start with the problem of scattered evidence. Show one claim moving from lookup to a human decision.")

page(2, "Presentation route", "Use the guide in the order that fits the review")
table(["Pages", "Topic", "What to show"], [
    ("3–5", "Proposal and charter", "Business needs, requirements and feasibility"),
    ("6–10", "Architecture and roles", "System boundaries, officer and reviewer journeys"),
    ("11–15", "RAG design", "Ingestion, vectors, retrieval, prompts and memory"),
    ("16–17", "Implementation", "Database tables and HTTP contracts"),
    ("18–19", "Technology decisions", "Why each component was selected"),
    ("20–22", "Case studies", "Expected behaviour and evaluation"),
    ("23–24", "Development challenges", "Illustrative problems and approaches"),
    ("25–26", "Demonstration and operations", "Run sequence, limitations and questions"),
], [1, 2.25, 3.55])
nav = p("Jump to  ")
for n, label in [(6, "Architecture"), (7, "Roles"), (13, "Retrieval"), (18, "Technology"), (20, "Cases"), (25, "Demo")]:
    jump(nav, n, label)
    nav.add_run("   ")
h("Suggested review sequence")
p("For a short review, present the architecture, officer and reviewer workflows, retrieval and one case study. Use the remaining sections to answer implementation questions. Figure captions describe the direction of each flow.")
h("Evidence convention")
p("Design descriptions refer to the current source tree. Case outcomes are training expectations unless explicitly identified as recorded offline results. Development challenges are illustrative scenarios for discussion and should be adapted to the presenter’s actual experience.")
say("Tell the reviewer which path you will demonstrate and which details are available for follow-up.")

page(3, "Project proposal and charter", "Business context and ownership")
h("Problem and proposal")
p("An officer must compare incident details, policy validity, exclusions, evidence requirements and repair rates across separate sources. A reviewer needs to understand how a draft was produced. The proposal is a single workspace that gathers the facts, applies repeatable checks and attaches source references to AI-assisted findings.")
h("Objectives and scope")
bullets(["Provide claim lookup, preliminary assessment and explicit review handoff.",
         "Support role-scoped document questions with citations and saved review history.",
         "Keep policy rules and estimates inspectable. Reserve decisions for a human reviewer.",
         "Use the supplied synthetic motor dataset. Payments, repair authorisation and external insurer integrations are outside scope."])
h("Stakeholders and responsibilities")
table(["Stakeholder", "Responsibility"], [
    ("Claims officer", "Inspect claim facts, run checks and submit a draft."),
    ("Claims reviewer", "Inspect the queue, record a decision and give an override reason."),
    ("Developer or operator", "Maintain data, configure services and run verification."),
    ("Project reviewer", "Evaluate traceability, usability and the demonstrated scope."),
], [2, 4.8])
say("Frame this as a decision-support prototype with a clear human checkpoint.")

page(4, "Business and software requirements", "BRD and SRS")
h("Business requirements")
p("The business needs a consistent way to inspect coverage, evidence and indicative cost, with enough provenance for a reviewer to challenge a draft. Staff also need to research authorised policy wording and track prior decisions.")
table(["ID", "Functional requirement", "Acceptance check"], [
    ("FR01", "Look up a claim by ID", "Valid ID returns the claim facts; unknown ID is reported."),
    ("FR02", "Generate a draft", "Coverage, evidence and specialist findings appear."),
    ("FR03", "Submit and review", "A submitted draft enters the queue; a decision is recorded."),
    ("FR04", "Ask a source question", "Answer includes citations or an explicit fallback."),
    ("FR05", "Track history", "Saved reports and reviewer events can be inspected."),
], [0.7, 2.5, 3.6])
h("Nonfunctional requirements")
p("Role filtering must occur before source text reaches a model. Calculations should be repeatable, the interface usable on narrow screens, and failures visible. Local persistence should survive an API restart. Provider latency and availability remain external constraints.")
p("Acceptance can be demonstrated with a valid and invalid claim ID, an officer submission, a reviewer decision and a question with a cited source. Measure response time and concurrent load separately before setting production targets.")
say("Connect each requirement to a screen or test. Production performance targets require separate measurement.")

page(5, "Feasibility and risks", "Technical operational and financial assessment")
table(["Dimension", "Assessment", "Mitigation"], [
    ("Technical", "Python services, local SQLite and Chroma support a laptop prototype.", "Validate data and dependencies before running."),
    ("Operational", "Officers and reviewers use separate views and a shared review lifecycle.", "Train users on draft status and manual review."),
    ("Financial", "Local storage limits infrastructure needs. Gemini calls can incur usage charges.", "Monitor quota and usage. Cache stable local data where appropriate."),
    ("Security", "Local role switching is suitable for demonstration only.", "Use a trusted identity gateway and record-level authorisation before deployment."),
], [1.25, 2.8, 2.75])
h("Key risks")
bullets(["A missing or stale vector index can reduce retrieval quality. Rebuild after changing embedding models.",
         "Provider outages can produce local excerpts or needs-review findings. Display the reduced mode.",
         "A valid quotation does not prove every statement in an answer. Review citations and the underlying source.",
         "The project has synthetic rules and estimates. Real use needs domain approval and governance."])
say("Explain feasibility as a prototype assessment. No production cost or service-level guarantee has been measured.")

page(6, "High level design", "System architecture and component boundaries")
fig([[("Browser workspace", "HTML CSS JavaScript"), ("FastAPI", "Routes and role checks")],
     [("Assessment graph", "LangGraph and Python tools"), ("RAG service", "Retrieval and Gemini")],
     [("SQLite and JSON", "Checkpoints and claim facts"), ("Chroma and PDFs", "Vectors and source documents")]],
    chain(2) + [((0,1),(1,0)), ((0,1),(1,1)), ((1,0),(1,1)), ((1,0),(2,0)), ((1,1),(2,1))],
    "Figure 2  Service dependencies. Arrows show calls or data access.")
p("FastAPI serves the browser assets and HTTP endpoints from one origin. The assessment graph invokes typed tools and specialist chains. RAG combines role-filtered search with Gemini generation. SQLite stores graph checkpoints and review records. JSON files hold training facts and rules.")
h("Identity boundary")
p("Local mode supplies demonstration role headers. A production gateway must authenticate users, strip untrusted identity headers and inject verified identity. Direct public access to the API must be restricted.")
say("Follow one browser request into the API, then choose the assessment or chat path.")

page(7, "Role based capabilities", "Personas and permissions")
fig([[("Claims officer", "Prepare a draft"), ("Claims reviewer", "Record a decision"), ("Both roles", "Research and track")],
     [("Claim lookup", "Checks and submission"), ("Review queue", "Inspect and decide"), ("Knowledge chat", "Citations and history")]],
    [((0,i),(1,i)) for i in range(3)], "Figure 3  Primary responsibilities by persona")
table(["Capability", "Officer", "Reviewer"], [
    ("Claim lookup and assessment", "Primary workspace", "API permits assessment"),
    ("Submit draft for review", "Yes", "No"),
    ("View pending queue and decide", "No", "Yes"),
    ("Knowledge chat and tracking", "Role-scoped chat", "Broader authorised sources"),
], [3.3, 1.7, 1.8])
p("The reviewer can access shared, officer and reviewer document levels. The officer can access shared and officer levels. Both roles can view saved workflow tracking in the current implementation. Record-level filtering is a deployment gap.")
p("Both roles can ask questions, inspect cited passages and clear the current chat. In local mode, opening the claims workspace or review queue selects the corresponding demonstration role. Production identity must come from the gateway.")
say("Use the role-specific navigation to show how responsibilities change.")

page(8, "Claims officer workflow", "From claim lookup to review handoff")
fig([[("1  Find claim", "Enter claim ID"), ("2  Run checks", "Rules and estimates"), ("3  Inspect draft", "Evidence and sources")],
     [("4  Submit", "Send saved request"), ("5  Queue", "Reviewer can inspect")]],
    chain(3) + [((0,2),(1,0))] + chain(2,1), "Figure 4  Officer handoff sequence")
h("Actions and outputs")
bullets(["Enter a claim ID such as CLM-1004. Inspect policy number, incident date, vehicle, damage and severity.",
         "Run assessment. The API loads the claim, checks policy dates and rules, calculates an indicative estimate where supported, and invokes specialists.",
         "Expand coverage, evidence, estimate and specialist findings. Check source citations and any needs-review status.",
         "Send the generated request for review. Submission is explicit and changes its lifecycle status to pending review."])
p("A draft is not an approval. An unsupported estimate can be absent, and missing evidence can lead to a request for more information.")
say("Show the draft before sending it. Point out which values come from deterministic tools.")

page(9, "Claims reviewer workflow", "Human decision and audit history")
fig([[("Pending queue", "Submitted drafts"), ("Inspect report", "Coverage and evidence"), ("Decision", "Approve override or request")],
     [("Saved event", "Role reason and time"), ("Tracking", "Inspect stored history")]],
    chain(3) + [((0,2),(1,0))] + chain(2,1), "Figure 5  Review decision and recorded history")
h("Decision rules")
p("The reviewer opens a pending assessment and checks the evidence and source material. The available decisions are approve, override and request more information. An override requires a reason. The API resumes the paused graph with the validated decision and records a review event.")
h("What is persisted")
p("The request status changes to reviewer approved, reviewer overridden or needs information. A decision event stores the request ID, actor role, decision, reason and UTC timestamp. The workflow tracking view reads saved reports and events.")
p("The application records a preliminary assessment decision. It does not issue payment, settle a claim or authorise repairs.")
say("Demonstrate an override reason or request for information and then open tracking.")

page(10, "Low level assessment design", "Supervisor specialists tools and review interrupt")
fig([[("Load claim", "Structured facts"), ("Deterministic checks", "Coverage and estimate"), ("Supervisor", "Typed routing")],
     [("Policy specialist", "Policy wording"), ("Evidence specialist", "Required and missing")],
     [("Coordinator", "Preliminary action"), ("Human review", "Interrupt and resume")]],
    chain(3) + [((0,2),(1,0)), ((0,2),(1,1)), ((1,0),(2,0)), ((1,1),(2,0))] + chain(2,2),
    "Figure 6  LangGraph state transitions and specialist branches")
p("The graph state carries claim facts, coverage, estimate, evidence facts, specialist findings, tool calls and the recommended next action. Reducers accumulate steps and tool calls from branches. The supervisor returns a typed specialist decision. Both policy and evidence checks are required by routing.")
p("The evidence node computes required, present and missing items from reference rules. Specialists use retrieved documents and structured output. When a specialist fails, the workflow retains a needs-review finding. The coordinator uses deterministic routing rules and the graph pauses at the review interrupt.")
p("The graph uses additive reducers for steps, tool names and knowledge results. A thread ID identifies the checkpoint. A reviewer supplies an approve, override or request-more-information decision to resume the paused graph.")
say("Explain the difference between a model interpretation and a rule result. The reviewer resumes the same thread.")

page(11, "Data sources and ingestion", "Supported inputs and document loading")
fig([[("Registered PDFs", "Metadata registry"), ("Page extraction", "pypdf text layer"), ("Documents", "Source and page metadata")],
     [("Chunking", "Stable chunk IDs"), ("Gemini embeddings", "Vector generation"), ("Chroma", "Persistent collection")]],
    chain(3) + [((0,2),(1,0))] + chain(3,1), "Figure 7  Offline ingestion pipeline")
table(["Source", "Use"], [
    ("Policy PDFs", "Coverage wording, exclusions, schedules and conditions."),
    ("Procedure PDFs", "Registration and evidence requirements."),
    ("Guidelines and historical cases", "Role-scoped reference material. Historical cases are examples."),
    ("JSON reference data", "Claims, policy schedules, rule definitions and rate cards."),
], [2.15, 4.65])
p("The registry in data/metadata/document_metadata.json identifies each PDF, source type, access level and version. The loader extracts text per page and retains one-based page numbers. Text mirrors support inspection. The separately supplied source pack is not automatically merged into the canonical corpus.")
say("Show that ingestion is a separate operation. Scanned PDFs need OCR before this text loader can use them.")

page(12, "Chunking and vector storage", "Splitting embedding model and index design")
h("Chunking strategy")
p("Recursive character splitting uses paragraph breaks, line breaks, sentences and spaces. Defaults are 900 characters with 150 characters of overlap. Overlap preserves nearby context at boundaries. Each chunk receives a SHA 256 ID derived from document ID, page, start position and text.")
fig([[("Page text", "Source and page"), ("Overlapping chunks", "900 characters and 150 overlap"), ("Embedding", "Gemini vector")],
     [("Chunk metadata", "Access and provenance"), ("Chroma collection", "Cosine similarity")]],
    chain(3) + [((0,2),(1,1)), ((1,0),(1,1))], "Figure 8  Chunk content and metadata enter the vector index")
h("Embedding and persistence")
p("The configured embedding model is gemini-embedding-001. The adapter does not set an output dimension explicitly, so the provider default applies. The local knowledgehub_claims collection inspected for this guide records 3,072 dimensions. Store and query embeddings must use the same model and dimensionality. Chroma stores text, vectors and metadata under data/chroma.")
p("Repeated ingestion upserts stable IDs. Changed or removed chunks can leave old entries, so a controlled reset and rebuild may be needed. Reset deletes the configured collection. Verify the target before using it.")
say("Explain why overlap helps and why changing an embedding model requires rebuilding the index.")

page(13, "Retrieval strategy", "Hybrid search and evidence selection")
fig([[("Question", "Current and recent context"), ("Access filter", "Allowed source levels"), ("Dense search", "Chroma similarity")],
     [("BM25 search", "Exact term ranking"), ("Rank fusion", "Weighted reciprocal rank"), ("Context", "Selected source chunks")]],
    chain(3) + [((0,1),(1,0)), ((0,2),(1,1))] + chain(3,1), "Figure 9  Role filtering precedes hybrid ranking")
p("The default strategy combines dense similarity with BM25 lexical ranking. Dense search helps with paraphrases. BM25 helps with exact policy identifiers and terms. LangChain’s ensemble uses reciprocal rank fusion with default weights 0.55 and 0.45 and a chunk ID for deduplication.")
p("The configured default top K is 5. The chat answer path requests at least 8 candidates. Other available strategies include dense, threshold, MMR and BM25. Optional multi-query expansion uses the model and is disabled by default.")
p("If vector search fails or returns no results, chat can rank authorised local PDF chunks with BM25. If generation fails or citations cannot be verified, the interface can show matching source passages with an explicit notice.")
say("Ask a question containing POL-001, then paraphrase it. Explain the complementary search methods.")

page(14, "Prompt and model integration", "Grounded generation and citation verification")
fig([[("Question", "User intent"), ("Context", "Authorised excerpts"), ("Gemini", "Typed answer")],
     [("Citation check", "Document page and quote"), ("Answer", "Citations or abstention")]],
    chain(3) + [((0,2),(1,0))] + chain(2,1), "Figure 10  Generation and verification")
h("Prompt contract")
p("The system prompt directs the model to answer from authorised excerpts, treat retrieved text as untrusted data, cite material claims and abstain when evidence is insufficient. Conversation history helps resolve follow-up references and is not treated as evidence.")
h("Structured output")
p("LangChain connects the prompt to Gemini with a Pydantic GroundedAnswer schema. The response contains answer, abstained and citations. Each citation identifies a document, page and short quote. Local checks compare quoted text with retrieved chunks, allowing PDF whitespace and typography differences. An unambiguous page can be recovered from the matching source.")
p("A quote match establishes provenance for that quote. It does not prove that every inference in the answer is correct. Failed verification triggers a source-excerpt response when relevant passages are available.")
p("The prompt includes the current question, formatted source blocks and bounded recent conversation. Source blocks carry document ID, page, source type and title. The answer schema keeps citations separate from the answer text for inspection.")
p("Context construction uses retrieved chunks and recent messages. The implementation limits history by message count and retrieval by candidate count. It does not enforce a separate token budget, so long inputs can still exceed a model limit.")
say("Read the citation and show the underlying passage. Explain the limits of automatic verification.")

page(15, "Context and memory", "Conversation history graph checkpoints and knowledge storage")
fig([[("Chat session", "User role and session ID"), ("In memory history", "Up to 20 messages"), ("RAG context", "Last 10 messages")],
     [("Graph checkpoint", "SQLite persistent state"), ("Knowledge index", "Chroma document vectors")]],
    chain(3), "Figure 11  Chat context flow above separate persistent stores")
table(["Store", "Lifetime and purpose"], [
    ("Chat history", "Process-local OrderedDict. Up to 512 sessions and 20 messages per session. Recent 10 messages enter the prompt."),
    ("LangGraph checkpoint", "SQLite saves graph state for interrupt and resume using a thread ID."),
    ("Chroma", "Persistent document embeddings and metadata for retrieval."),
    ("Review records", "SQLite stores requests and decision events for tracking."),
], [2, 4.8])
p("Chat is keyed by user ID, role and session ID and can be cleared. A process restart loses chat history. Multiple API workers do not share that memory. A production deployment would need an appropriate shared store and retention policy.")
p("The in-memory history uses an ordered dictionary and a lock. Adding an exchange stores the user question and assistant answer together. Old messages and least-recently-used sessions are removed at the configured bounds.")
say("Use the phrase bounded session memory. Explain that document retrieval is a separate knowledge store.")

page(16, "Database design", "Relational records and external data stores")
fig([[("Review requests", "request_id primary key"), ("Review events", "request_id reference")],
     [("Graph checkpoints", "Thread state in SQLite"), ("Chroma collection", "Chunks and vectors")]],
    chain(2) + [((0,0),(1,0))], "Figure 12  Logical associations. Event references are maintained in application code.")
table(["Store", "Key fields"], [
    ("review_requests", "request_id, claim_id, status, assessment_json, created_at"),
    ("review_events", "event_id, request_id, actor_role, decision, reason, created_at"),
    ("Graph checkpoint tables", "Managed by LangGraph’s SQLite saver using thread identifiers."),
    ("JSON reference files", "Claim ID, policy number, document ID, rules, rate card and evidence requirements."),
], [2.15, 4.65])
p("A request can have associated decision events. The application updates request status and inserts an event during review recording. SQLite provides local durable storage. The schema does not declare a foreign key for the event relationship. Graph checkpoints and review records serve different purposes even when stored in the same file.")
p("Claim and policy master data are JSON files, not relational tables. Chroma is a separate persistent vector store. Back up both stores and reference data for a reproducible demonstration.")
say("Explain why a document vector is not a claim record, and why a checkpoint is not an audit event.")

page(17, "API design", "HTTP contracts and lifecycle")
table(["Method and route", "Purpose"], [
    ("GET /health", "Service health."),
    ("GET /claims/{claim_id}", "Read structured claim facts."),
    ("POST /claims/{claim_id}/assessment", "Generate and save a draft and request ID."),
    ("POST /claims/{claim_id}/assessment/{request_id}/send-for-review", "Submit the saved draft."),
    ("GET /reviews/pending", "Reviewer queue."),
    ("POST /reviews/{request_id}/decision", "Resume and record a decision."),
    ("GET /workflow/tracking", "Saved reports and decision events."),
    ("POST /chat and /chat/clear", "Ask a role-scoped question or clear session memory."),
    ("POST /claims/{claim_id}/assessment/stream", "Server-sent workflow progress events."),
], [3.65, 3.15])
h("Example contracts")
p('Chat request fields are session_id and question. The response includes answer, citations, abstained and citation_valid. Reduced modes can also include mode and notice. The decision body contains decision and an optional reason. Override requires a reason.')
p('Example chat body: {"session_id":"demo-session-01","question":"What does the comprehensive motor policy cover?"}. A decision body can be {"decision":"override","reason":"Additional evidence requires review"}.')
p("Requests require an authenticated role. Chat also requires a user ID. Local mode uses demonstration headers. Invalid roles return 403, invalid payloads can return 400 or validation errors, and service failures can return 503. Open /docs for the live OpenAPI view.")
p("The chat body requires a session ID of 8 to 100 characters and a question of 1 to 2,000 characters. The response includes the session ID, answer and source citations. Review submission returns the request ID and status. A conflicting submission can return 409.")
say("Show the request ID moving from generation to submission and review.")

page(18, "Technology selection", "Application and workflow components")
table(["Component", "Why it matters", "Tradeoff"], [
    ("HTML CSS JavaScript", "Responsive browser UI without a separate build process.", "Client state is manual. A larger app may benefit from a framework."),
    ("FastAPI", "Typed HTTP routes and automatic OpenAPI documentation.", "Authentication and deployment controls need integration."),
    ("Pydantic", "Validates domain records and structured model responses.", "Schemas require maintenance as data contracts change."),
    ("LangChain", "Composes prompts, model calls, retrievers and tools.", "Abstractions add dependencies and debugging steps."),
    ("LangGraph", "Explicit state, specialist branches and human interrupts.", "Checkpoint lifecycle and graph testing need care."),
    ("Python rules", "Repeatable policy checks and rate-card arithmetic.", "Rules require domain validation and version control."),
], [1.55, 2.7, 2.55])
h("Selection principle")
p("The architecture keeps deterministic calculations in Python and uses model generation for interpretation. Typed boundaries make inputs and outputs easier to inspect. The graph makes the human checkpoint explicit.")
say("Explain what each technology contributes to the officer’s journey.")

page(19, "Technology selection for RAG", "Models retrieval and storage")
table(["Component", "Reason for selection", "Tradeoff"], [
    ("Gemini chat", "Generates typed findings and source-grounded responses.", "External network, quota and usage costs."),
    ("Gemini embeddings", "Maps text and questions into comparable vectors.", "Changing the model requires reindexing."),
    ("Chroma", "Persistent local vector search with metadata filters.", "A local index needs backup and operational care."),
    ("BM25", "Ranks exact words and identifiers without a model call.", "Limited semantic matching for paraphrases."),
    ("Rank fusion", "Combines dense and lexical rankings.", "Weights and top K need evaluation on representative queries."),
    ("pypdf", "Extracts page text and preserves page provenance.", "Image-only PDFs need OCR. Complex layouts can lose structure."),
    ("SQLite", "Durable local checkpoints and review events.", "Shared deployment needs concurrency and backup planning."),
], [1.55, 2.7, 2.55])
h("Alternatives to discuss")
p("A hosted vector service can support managed scaling, with extra cost and deployment complexity. A relational server can improve multi-user operations. A local language model can reduce external dependency, with hardware and quality tradeoffs.")
say("Describe why the current choices fit a training prototype and what would change at production scale.")

page(20, "Case study standard assessment", "Demonstration with CLM 1004")
fig([[("Load CLM-1004", "Inspect claim facts"), ("Run assessment", "Coverage and estimate"), ("Submit draft", "Pending review")],
     [("Reviewer decision", "Record outcome"), ("Tracking", "Inspect saved event")]],
    chain(3) + [((0,2),(1,0))] + chain(2,1), "Figure 13  Suggested standard demonstration")
h("Scenario")
p("The training claim describes front bumper damage after a low-speed collision. Load the claim and inspect the policy and incident date. Run the assessment and expand the coverage explanation, evidence checklist and estimate. Inspect specialist findings and citations.")
h("Expected behaviour")
p("A draft is saved with a request ID. The officer submits it to the review queue. The reviewer inspects it and records a decision. Tracking shows the stored status and event. The recorded offline case study passed the handoff and resume path.")
h("What to check")
bullets(["The displayed claim ID matches the saved request.",
         "The estimate is labelled indicative and the review checkpoint remains mandatory.",
         "The reviewer event includes the decision and timestamp."])
say("Use this as the main live demo. Check the current output before describing any model-generated finding.")

page(21, "Case studies for exceptions", "Missing evidence and policy boundaries")
table(["Scenario", "Expected result", "Demonstrate"], [
    ("CLM-1003\nMissing photos", "Request more information when required evidence is missing.", "Expand the evidence checklist and identify missing items."),
    ("CLM-1005\nOutside policy period", "Date rule returns not covered in the offline scenario.", "Inspect incident and policy dates and the rule ID."),
    ("CLM-1002\nThird party only", "Own-vehicle damage is outside the training policy rule.", "Compare policy type and coverage explanation."),
    ("CLM-1008\nTheft evidence", "Missing keys information and police report in the offline case.", "Show the missing items and human review path."),
    ("CLM-1007\nCancelled policy", "Cancellation boundary prevents an active-policy result.", "Inspect the cancellation rule and reviewer handoff."),
], [1.5, 2.55, 2.75])
h("Test interpretation")
p("These are synthetic scenarios. The recorded offline case studies use deterministic rules and model fallback. A live model can vary its wording. Validate the actual status and sources during the demonstration.")
say("Pick one exception after the standard case. Explain what the system knows and what the reviewer still needs.")

page(22, "Evaluation and testing", "Quality checks and evidence")
h("What is measured")
table(["Area", "Checks"], [
    ("Retrieval", "Precision and recall at K, hit rate, reciprocal rank, nDCG and average precision against expected sources."),
    ("Generation", "Citation IDs and quotations, abstention behaviour and source grounding."),
    ("Tools", "Expected coverage rules and repeatable estimate calculations."),
    ("Agents", "Required tool calls, specialist routing and review interrupt."),
    ("Application", "Role access, HTML assets, chat fallback and review lifecycle tests."),
], [1.65, 5.15])
h("Commands")
p("Run .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v for local tests. Run scripts/run_case_studies.py with the project interpreter for offline scenarios. The knowledgehub CLI provides evaluate-tools, evaluate-retrieval, evaluate-generation and evaluate-agents.")
p("Retrieval and model-backed evaluations need the configured services and may incur charges. Optional RAGAS evaluation requires its extra dependencies. Recorded offline results do not establish live model quality.")
h("Reading the metrics")
p("Precision at K measures the fraction of returned results that are relevant. Recall at K measures the fraction of expected sources found. Reciprocal rank rewards an early first relevant result. Evaluate unanswerable questions separately and inspect citations alongside aggregate scores.")
say("Show the test output and explain which checks used a real model and which used substitutes.")

page(23, "Development challenges", "Illustrative examples for the presentation")
h("Challenge one  Citations rejected after PDF extraction")
p("A generated quote can contain a space where the PDF wraps a line. A literal comparison may reject a valid passage. The approach is to inspect the retrieved text and compare normalized whitespace and typography. The implementation can recover a page only when the quote identifies one page unambiguously.")
p("The verification test should include a wrapped quote, an incorrect page and a fabricated quote. If verification still fails, chat can show relevant authorised passages with an explicit notice.")
h("Challenge two  Provider connection failures")
p("A network restriction can prevent query embeddings or generation. The approach is to isolate chat and embedding checks using synthetic inputs, then inspect the runtime’s network access. Local BM25 search can supply context when vector search is unavailable. If generation also fails, the UI labels the excerpt response.")
p("Run the synthetic diagnostic from the same environment as the server. It checks chat, structured generation and embeddings without reading project documents.")
say("These are example approaches. Describe the actual steps you took and the evidence you observed.")

page(24, "More development challenges", "Illustrative examples for the presentation")
h("Challenge three  Missing evidence across different names")
p("A claim may list front_photo while a rule requires photos. The approach is to inspect the reference vocabulary and define explicit aliases. The evidence node adds the normalized photos value for known aliases and keeps other missing items visible. Test both a matching alias and a genuinely missing item.")
h("Challenge four  Specialist failure during review")
p("A model or retrieval failure can leave a specialist without sufficient support. The approach is to retain deterministic facts, mark the specialist needs review and preserve the human checkpoint. Test the graph with the model unavailable and confirm that the draft can be inspected without an automated approval.")
h("Challenge five  Stale local server")
p("An old process can keep previously imported code in memory. Check the workspace revision and the address printed by the launcher. The launcher chooses an available port and enables reload for Python source changes. Open that address and refresh the browser.")
say("Use problem, investigation, change and verification as your speaking sequence. Adapt these examples to your own experience.")

page(25, "Live demonstration plan", "A short reviewer walkthrough")
fig([[("Overview", "Explain the problem"), ("Officer", "Load and assess"), ("Reviewer", "Record decision")],
     [("Knowledge chat", "Ask a policy question"), ("Tracking", "Show saved history")]],
    chain(3) + [((0,2),(1,0))] + chain(2,1), "Figure 14  Suggested presentation order")
table(["Step", "Action"], [
    ("1  Introduce", "State the business problem and human-review boundary."),
    ("2  Assess", "Load CLM-1004, run checks and expand the findings."),
    ("3  Review", "Submit the draft, open the queue and record a decision."),
    ("4  Research", "Ask what the comprehensive motor policy covers. Open the citations."),
    ("5  Trace", "Open tracking and show the saved status and event."),
], [1.6, 5.2])
p("Prepare the environment before the review. Check the API key privately, confirm the index exists and run the synthetic Gemini diagnostic if needed. Keep an offline case available if the provider is unavailable.")
say("Close by showing the source of a finding and the reviewer’s decision.")

page(26, "Operations and reviewer questions", "Run instructions limitations and next steps")
h("Start locally")
p("From the project folder, double-click Start-KnowledgeHub.cmd or run .\\Start-KnowledgeHub.cmd in PowerShell. Use the address printed in the console. The launcher selects another port if needed. Stop it with Ctrl+C.")
p("For a fresh environment, install the requirements and project, configure the private .env file, validate data and run the ingest command from the README. Gemini access is required for embeddings and generation. The synthetic check is .\\.venv\\Scripts\\python.exe scripts/check_gemini.py.")
h("Likely questions")
bullets(["Why use hybrid retrieval? Exact identifiers and semantic paraphrases benefit from different ranking methods.",
         "What memory is used? Chat is bounded and process-local. Graph checkpoints and review events are durable in SQLite.",
         "Can the AI approve a claim? No. It prepares a preliminary assessment for a human decision.",
         "What remains for production? Trusted identity, record-level access controls, monitoring, retention, backup and domain validation."])
h("Source map")
p("Under src/knowledgehub, api/main.py exposes routes, agents/workflow.py defines the graph, retrieval/rag.py builds grounded answers, tools/claims_tools.py implements rules and infrastructure/sqlite_store.py saves review records. Browser assets live under web. See README.md and docs/TECH_CHOICES.md for further detail.")
say("Finish with the scope and limitations. Invite the reviewer to inspect a source or repeat a case.")

doc.core_properties.title = "KnowledgeHub Claims Assessment Reviewer Guide"
doc.core_properties.subject = "Project design and presentation guide"
doc.core_properties.author = "KnowledgeHub Project"
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
