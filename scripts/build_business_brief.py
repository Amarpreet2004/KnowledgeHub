"""Create the KnowledgeHub business presentation as a nine-page PDF."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/pdf/KnowledgeHub_Business_Presentation.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
for name, filename in [("Segoe", "segoeui.ttf"), ("Bold", "segoeuib.ttf")]:
    pdfmetrics.registerFont(TTFont(name, "C:/Windows/Fonts/" + filename))

W, H = 1000, 625
BG, INK, MUTED, TEAL, LINE, LIGHT, BLUE, GOLD = [
    HexColor(x) for x in ("#F5F8F9", "#163442", "#506773", "#087D78",
                         "#C8DADD", "#DFF1ED", "#E2EEF8", "#FFF0D6")]
c = canvas.Canvas(str(OUT), pagesize=(W, H))
c.setTitle("KnowledgeHub | Claims Assessment")
c.setAuthor("KnowledgeHub")

def box(x, y, w, h, fill=BLUE, stroke=LINE):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.roundRect(x, y, w, h, 12, fill=1, stroke=1)

def text(s, x, y, size=14, font="Segoe", color=INK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, y, s)

def wrap(s, x, y, width, size=15, color=MUTED, font="Segoe", leading=21):
    for line in simpleSplit(s, font, size, width):
        text(line, x, y, size, font, color)
        y -= leading
    return y

def arrow(x1, y1, x2, y2):
    import math
    c.setStrokeColor(TEAL)
    c.setFillColor(TEAL)
    c.setLineWidth(1.7)
    c.line(x1, y1, x2, y2)
    a = math.atan2(y2-y1, x2-x1)
    p = c.beginPath()
    p.moveTo(x2, y2)
    for v in (-0.48, 0.48):
        p.lineTo(x2-9*math.cos(a+v), y2-9*math.sin(a+v))
    p.close()
    c.drawPath(p, fill=1, stroke=0)

def slide(n, title, subtitle):
    c.setFillColor(BG)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.bookmarkPage("s"+str(n))
    c.addOutlineEntry(title, "s"+str(n), 0, False)
    text("KNOWLEDGEHUB  /  CLAIMS INTELLIGENCE", 42, 593, 11, "Bold", TEAL)
    text(title, 42, 548, 30, "Bold")
    wrap(subtitle, 43, 520, 905, 15)
    c.setStrokeColor(LINE)
    c.line(42, 40, 958, 40)
    text("KnowledgeHub   |   Business review", 43, 20, 10, color=MUTED)
    text(f"{n:02} / 09", 904, 20, 10, "Bold", TEAL)

def card(x, y, w, h, title, body, fill=BLUE):
    box(x, y, w, h, fill)
    text(title, x+15, y+h-27, 17, "Bold")
    wrap(body, x+15, y+h-49, w-30, 13, leading=18)

def strip(s):
    box(42, 57, 916, 44, LIGHT)
    wrap(s, 57, 74, 885, 13, TEAL, "Bold", 16)

def row(items, y=275, h=120):
    gap = 28
    w = (916-gap*(len(items)-1))/len(items)
    for i, (title, body) in enumerate(items):
        x = 42+i*(w+gap)
        card(x, y, w, h, title, body, LIGHT if i%2 else BLUE)
        if i < len(items)-1:
            arrow(x+w+3, y+h/2, x+w+gap-3, y+h/2)

slide(1, "KnowledgeHub", "Motor insurance claims assessment")
text("A clearer path from claim evidence to human review", 43, 444, 24, "Bold")
wrap("A decision support workspace that brings policy rules, repair estimates and cited documents into one preliminary assessment.", 43, 407, 790, 18, leading=26)
row([("Claim facts", "Structured claim and policy data"), ("Assessment", "Rules, evidence and specialists"), ("Human review", "Recorded decision and history")], 205, 125)
strip("Scope  |  Training data and preliminary assessments. Human reviewers retain decision authority.")
c.showPage()

slide(2, "The business need", "Claims teams must reconcile several sources before they can review a case.")
card(42, 270, 290, 190, "Fragmented evidence", "Policy dates, incident details, documents and rate cards live in different sources.")
card(355, 270, 290, 190, "Manual checking", "Officers must compare coverage rules, missing evidence and indicative costs.", LIGHT)
card(668, 270, 290, 190, "Review traceability", "Reviewers need the original findings and a record of their decision.")
wrap("KnowledgeHub brings these checks into a shared workflow with source citations and a recorded review outcome.", 43, 205, 860, 19, INK, "Bold", 26)
strip("Business objective  |  Make preliminary assessments easier to inspect and explain.")
c.showPage()

slide(3, "System architecture", "The browser connects to one API. Assessment and knowledge search use separate services.")
card(42, 340, 260, 115, "Web workspace", "HTML, CSS and JavaScript", LIGHT)
card(350, 340, 260, 115, "FastAPI", "Role checks and HTTP routes")
card(658, 340, 300, 115, "LangGraph", "Assessment and human checkpoint", LIGHT)
arrow(305,397,346,397)
arrow(613,397,654,397)
card(42, 146, 270, 115, "Python tools", "Coverage and repair estimates use JSON data")
card(350, 146, 270, 115, "RAG service", "Role filtered search with Chroma and BM25", LIGHT)
card(658, 146, 300, 115, "Gemini and SQLite", "Model generation and embeddings. SQLite stores checkpoints and reviews.")
c.setStrokeColor(TEAL)
c.setLineWidth(1.5)
c.line(808,337,808,298)
c.line(177,298,808,298)
arrow(177,298,177,265)
arrow(485,298,485,265)
arrow(808,298,808,265)
strip("FastAPI serves the workspace and API. SQLite keeps review records and graph checkpoints.")
c.showPage()

slide(4, "Claim assessment workflow", "Each claim is assessed once and handed off explicitly for review.")
row([("1  Select", "Choose an available claim or enter its ID."), ("2  Assess", "Run rules, evidence checks and estimate."), ("3  Submit", "Send the saved draft to the review queue."), ("4  Decide", "Approve, override or request information.")], 286, 145)
card(42, 130, 445, 118, "Claim availability", "Assessed claims leave the dropdown. Unsubmitted drafts can be reopened.", LIGHT)
card(513, 130, 445, 118, "Decision history", "Completed decisions are locked. Tracking displays the recorded review outcome.")
strip("Approval applies to the preliminary assessment. Original coverage findings remain visible in the history.")
c.showPage()

slide(5, "People and responsibilities", "Two roles share research and tracking while handling different stages of the claim.")
card(42, 230, 440, 220, "Claims officer", "Select a claim, inspect its facts and generate a draft. Review coverage, evidence and the indicative estimate before submitting.", LIGHT)
card(518, 230, 440, 220, "Claims reviewer", "Open a pending report, inspect its sources and record a decision. Overrides require a reason.")
card(240, 112, 520, 90, "Shared workspace", "Both roles can ask policy questions and inspect saved workflow history.")
strip("Local demonstrations switch roles through navigation. Production identity requires a trusted gateway.")
c.showPage()

slide(6, "Knowledge chat and retrieval", "Retrieval gives the model relevant policy and procedure passages to work with.")
row([("Question", "Include recent chat context for follow-ups."), ("Search", "Filter by role, then combine semantic and keyword rankings."), ("Generate", "Gemini answers using selected passages."), ("Verify", "Check cited quotations and return sources.")], 275, 155)
wrap("Chroma searches document vectors. BM25 helps match exact terms and identifiers. When the model is unavailable, the chat can show matching local passages.", 43, 222, 870, 17, INK, leading=23)
strip("Citations identify the document and page. Quotation checks support traceability and still require human judgment.")
c.showPage()

slide(7, "How the agents work", "A supervisor coordinates specialist checks around deterministic business tools.")
card(42, 340, 250, 115, "Python checks", "Policy dates, coverage rules and repair rates.")
card(350, 340, 250, 115, "Supervisor", "Routes work to both specialists.", LIGHT)
card(700, 370, 258, 90, "Policy specialist", "Interprets relevant policy wording.")
card(700, 245, 258, 90, "Evidence specialist", "Checks required and present evidence.", LIGHT)
arrow(295,397,346,397)
c.setStrokeColor(TEAL)
c.setLineWidth(1.5)
c.line(603,397,650,397)
c.line(650,290,650,415)
arrow(650,415,696,415)
arrow(650,290,696,290)
c.line(960,415,975,415)
c.line(975,220,975,415)
c.line(960,290,975,290)
c.line(650,220,975,220)
card(42, 115, 250, 125, "Human review", "SQLite preserves the checkpoint until a reviewer decides.")
card(350, 115, 250, 125, "Coordinator", "Combines findings and recommends the next step.", LIGHT)
arrow(650,220,604,220)
arrow(346,177,296,177)
strip("Rules produce repeatable results. Model findings can require manual review when supporting evidence is unavailable.")
c.showPage()

slide(8, "Example claim CLM-1004", "A training case illustrates the handoff from incident facts to a recorded decision.")
card(42, 290, 290, 165, "Claim facts", "Front bumper damage, hatchback, moderate severity. Policy POLICY-5004.")
card(355, 290, 290, 165, "Assessment", "Check the policy period and coverage rules, inspect evidence and calculate the indicative estimate.", LIGHT)
card(668, 290, 290, 165, "Review", "Submit the draft. The reviewer can approve, override with a reason or request information.")
wrap("For a contrasting case, open CLM-1003 and examine the missing evidence. Compare the checklist and recommended next action.", 43, 217, 865, 17, INK, leading=23)
strip("Use Workflow tracking to confirm the decision and timestamp. The estimate does not authorise repairs.")
c.showPage()

slide(9, "Technology and next steps", "The prototype separates repeatable calculations, document retrieval and human decisions.")
card(42, 294, 290, 166, "Application", "FastAPI and browser technologies serve the workspace. LangGraph manages the assessment checkpoint.")
card(355, 294, 290, 166, "Knowledge", "Gemini supports generation and embeddings. Chroma and BM25 retrieve relevant passages.", LIGHT)
card(668, 294, 290, 166, "Persistence", "SQLite stores review history and checkpoints. JSON holds claim facts and rules.")
wrap("Before production use, validate rules with insurance specialists, enforce record level access, and establish monitoring, backup and retention.", 43, 217, 870, 17, INK, leading=23)
strip("Next step  |  Validate representative cases and operational controls with the claims team.")
c.showPage()
c.save()
print(OUT)
