"""Render the KnowledgeHub business review as an eight-slide vector PDF."""
from pathlib import Path
from math import atan2, cos, sin
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/pdf/KnowledgeHub_Business_Review_8_Slides.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
for name, file in [("Body", "segoeui.ttf"), ("Strong", "segoeuib.ttf")]:
    pdfmetrics.registerFont(TTFont(name, "C:/Windows/Fonts/" + file))

W, H = 1200, 675
c = canvas.Canvas(str(OUT), pagesize=(W, H))
c.setTitle("KnowledgeHub | Claims Assessment Architecture")
c.setAuthor("KnowledgeHub")
NAVY, INK, MUTED, TEAL, BORDER, BG, PALE, BLUE, GOLD = [
    HexColor(v) for v in ("#112D3B", "#173746", "#496270", "#087E82",
                          "#C8D8DF", "#F4F8FA", "#E0F2EF", "#E6EFF8", "#F8EEDB")
]

def label(s, x, y, size=14, font="Body", color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, H-y, s)

def rect(x, y, w, h, fill, stroke=None, radius=8):
    c.setFillColor(fill)
    c.setStrokeColor(stroke or fill)
    c.roundRect(x, H-y-h, w, h, radius, fill=1, stroke=1)

def paragraph(s, x, y, width, size=15, color=MUTED, font="Body", leading=21):
    for line in simpleSplit(s, font, size, width):
        label(line, x, y, size, font, color)
        y += leading
    return y

def link(points):
    c.setStrokeColor(TEAL)
    c.setFillColor(TEAL)
    c.setLineWidth(1.7)
    for (x1,y1),(x2,y2) in zip(points, points[1:]):
        c.line(x1,H-y1,x2,H-y2)
    (x1,y1),(x,y) = points[-2:]
    a = atan2(y-y1, x-x1)
    p = c.beginPath()
    p.moveTo(x,H-y)
    for angle in (a-.48,a+.48):
        p.lineTo(x-9*cos(angle),H-(y-9*sin(angle)))
    p.close()
    c.drawPath(p,fill=1,stroke=0)

def node(x,y,w,h,title,detail="",fill=BLUE):
    rect(x,y,w,h,fill,BORDER)
    label(title,x+13,y+24,16,"Strong")
    if detail:
        paragraph(detail,x+13,y+45,w-26,13,MUTED,leading=17)

def begin(n, title, subtitle):
    rect(0,0,W,H,BG,radius=0)
    rect(0,0,W,10,TEAL,radius=0)
    label("KNOWLEDGEHUB   /   ARCHITECTURE REVIEW",40,37,11,"Strong",TEAL)
    label(title,40,78,30,"Strong")
    label(subtitle,41,107,16,"Body",MUTED)
    c.setStrokeColor(BORDER)
    c.line(40,H-125,1160,H-125)
    label("Motor claims  |  Business review",40,655,11,"Body",MUTED)
    label(f"{n:02} / 08",1105,655,11,"Strong",TEAL)
    c.bookmarkPage(f"slide{n}")
    c.addOutlineEntry(title,f"slide{n}",0,False)

def panel(title, items, x=882, y=148, w=278, h=424):
    rect(x,y,w,h,HexColor("#FFFFFF"),BORDER)
    label(title,x+17,y+29,17,"Strong",TEAL)
    pos=y+57
    for heading, body in items:
        label(heading,x+17,pos,15,"Strong")
        pos=paragraph(body,x+17,pos+20,w-34,14,MUTED,leading=19)+17

def takeaway(s):
    rect(40,574,1120,62,PALE)
    label("KEY POINT",55,599,12,"Strong",TEAL)
    paragraph(s,150,598,990,16,INK,"Strong",20)

def finish():
    c.showPage()

begin(1,"KnowledgeHub","Motor insurance claims assessment")
rect(40,150,1120,410,NAVY,radius=16)
label("BUSINESS REVIEW",70,191,12,"Strong",HexColor("#7CE0D0"))
label("Claims assessment",70,253,38,"Strong",HexColor("#FFFFFF"))
paragraph("A workspace for claims officers and reviewers to check policy cover, evidence and repair estimates.",70,292,550,20,HexColor("#D9E8ED"),leading=28)
label("Business scope",70,400,18,"Strong",HexColor("#7CE0D0"))
paragraph("Preliminary assessments, policy research and review records. Training data is used. Payments and repair authorisation are outside scope.",70,430,550,16,HexColor("#D9E8ED"),leading=23)
for y,t,d in [(185,"Claim facts","Policy and incident details"),(300,"Assessment","Rules, evidence and sources"),(415,"Human review","Decision and audit record")]:
    rect(700,y,410,80,HexColor("#214554"),HexColor("#42717B"))
    label(t,718,y+28,20,"Strong",HexColor("#FFFFFF"))
    label(d,718,y+54,15,"Body",HexColor("#C6E3E4"))
link([(905,265),(905,300)])
link([(905,380),(905,415)])
takeaway("KnowledgeHub brings claim facts and policy evidence together for a preliminary assessment. A human reviewer records the decision.")
finish()

begin(2,"High level system architecture","One browser workspace connects to assessment and knowledge services")
panel("Technology choices",[("FastAPI + browser","One HTTP service serves the HTML workspace and validated API routes."),("LangGraph + LangChain","The graph controls the workflow. Chains and tools connect prompts, retrieval and models."),("SQLite + Chroma","SQLite stores review state. Chroma stores searchable document vectors.")])
node(60,150,360,70,"Web workspace","Claims, review queue, chat and tracking",PALE)
node(475,150,360,70,"FastAPI","Role checks and request routing",BLUE)
link([(420,185),(475,185)])
link([(655,220),(655,240),(235,240),(235,260)])
link([(655,240),(655,260)])
node(60,260,350,95,"Assessment workflow","LangGraph supervisor, specialists and human review",BLUE)
node(475,260,360,95,"Knowledge service","Role filtered retrieval and grounded generation",PALE)
link([(235,355),(235,380),(155,380),(155,408)])
link([(235,380),(365,380),(365,408)])
link([(655,355),(655,380),(575,380),(575,408)])
link([(655,380),(760,380),(760,408)])
node(60,408,190,115,"JSON data","Claims, policies and rules")
node(270,408,190,115,"SQLite","Review records and checkpoints")
node(480,408,190,115,"Chroma","Document vectors and metadata")
node(690,408,145,115,"Gemini","Model and embeddings",GOLD)
takeaway("The web workspace sends requests to FastAPI. The API sends claim assessments to LangGraph and policy questions to the knowledge service. Each uses the data stores it needs.")
finish()

begin(3,"Implementation workflow","Document preparation builds the index. Live requests use the API and services.")
label("WORKFLOW STEP",60,160,12,"Strong",TEAL)
label("TECHNIQUE AND PURPOSE",470,160,12,"Strong",TEAL)
steps = [
    ("1  Load documents","Read PDF pages and keep source details.","PDF extraction","pypdf keeps page numbers for citations."),
    ("2  Split and index","Create searchable document chunks.","Text splitting and vectors","Split with overlap. Gemini embeds text and Chroma stores vectors."),
    ("3  Receive request","Route a claim or policy question.","FastAPI and Pydantic","Validate request data and check the user role."),
    ("4  Run the service","Assess a claim or search documents.","Python, LangGraph and RAG","Rules calculate facts. The graph coordinates checks. RAG finds sources."),
    ("5  Save and return","Show findings or a cited answer.","SQLite and JSON","Save review state in SQLite. Read claim facts and rules from JSON."),
]
for i,(title,detail,tech,reason) in enumerate(steps):
    y=174+i*78
    node(60,y,350,65,title,detail,PALE if i%2 else BLUE)
    node(470,y,360,65,tech,reason,GOLD if i%2 else BLUE)
    link([(410,y+33),(470,y+33)])
    if i<4:
        link([(235,y+65),(235,y+78)])
takeaway("Documents are prepared and indexed before users search them. Live requests then use the API, assessment tools or RAG, with review records saved in SQLite.")
finish()

begin(4,"RAG architecture","Retrieval augmented generation uses source passages to answer policy questions")
panel("Techniques and why",[("Dense search","Gemini turns text into vectors. Chroma finds passages with similar meaning, even when the words differ."),("BM25 + rank fusion","BM25 finds exact terms such as policy IDs. Rank fusion combines the two result lists and removes duplicates."),("Citation checks","Local checks match quotes to document IDs and pages so readers can inspect the source.")])
node(60,148,355,78,"User question","Identify the policy question",PALE)
node(480,148,350,78,"Role filter","Resolve allowed document access levels")
link([(415,187),(480,187)])
link([(655,226),(655,245),(235,245),(235,268)])
link([(655,245),(655,268)])
node(60,268,350,78,"Dense retrieval","Chroma similarity search",BLUE)
node(480,268,350,78,"Lexical retrieval","BM25 over authorised chunks",BLUE)
link([(235,346),(235,365),(445,365),(445,384)])
link([(655,346),(655,365),(445,365)])
node(270,384,350,70,"Rank fusion","Combine and deduplicate chunk IDs",PALE)
link([(445,454),(445,470),(235,470),(235,485)])
node(60,485,350,75,"Gemini generation","Answer using the selected excerpts",GOLD)
node(480,485,350,75,"Verify and cite","Check quotes, document IDs and pages",PALE)
link([(410,522),(480,522)])
takeaway("RAG searches authorised documents by meaning and keywords, then combines the results. Gemini uses the selected passages, and the system checks the cited quotes.")
finish()

begin(5,"LangGraph architecture","A stateful assessment graph coordinates specialist checks and pauses for human review")
panel("Graph controls",[("Shared state","Each step reads claim facts and adds its results. Coverage, estimates and specialist findings stay together in the report."),("Routing","The supervisor sends work to policy and evidence specialists. Both checks are required before the coordinator combines findings."),("Checkpoint","SQLite saves the paused graph. A reviewer decision resumes the same request so the review can be recorded.")])
node(60,150,235,75,"Load claim","Read structured record",PALE)
node(320,150,235,75,"Deterministic checks","Coverage and estimate",BLUE)
node(580,150,250,75,"Supervisor","Select specialist work",PALE)
link([(295,188),(320,188)])
link([(555,188),(580,188)])
link([(705,225),(705,246),(235,246),(235,270)])
link([(705,246),(655,246),(655,270)])
node(60,270,350,85,"Policy specialist","Interpret relevant policy excerpts",BLUE)
node(480,270,350,85,"Evidence specialist","Compare required and present evidence",BLUE)
link([(235,355),(235,376),(445,376),(445,395)])
link([(655,355),(655,376),(445,376)])
node(270,395,350,75,"Coordinator","Recommend review or more information",PALE)
link([(445,470),(445,480),(235,480),(235,495)])
node(60,495,350,65,"Human review","Pause and save checkpoint",GOLD)
node(480,495,350,65,"Resume","Record the reviewer decision",PALE)
link([(410,528),(480,528)])
takeaway("LangGraph runs the checks, gathers specialist findings and pauses for human review. The saved checkpoint lets the reviewer resume the same assessment.")
finish()

begin(6,"Role based workflow","Officers prepare assessments and reviewers record decisions")
panel("Access and state",[("Officer","Select an available claim, run the checks and inspect the draft. Send it to the review queue when ready."),("Reviewer","Open a pending report and check its evidence and sources. Approve, override with a reason or request more information."),("Shared access","Both roles can use knowledge chat and tracking. Completed decisions stay visible in tracking and cannot be changed.")])
label("CLAIMS OFFICER",60,165,12,"Strong",TEAL)
for x,t,d in [(60,"Select claim","Dropdown or ID lookup"),(320,"Generate draft","Review facts and findings"),(580,"Submit","Move to review queue")]:
    node(x,180,250,95,t,d,BLUE)
link([(310,228),(320,228)])
link([(570,228),(580,228)])
link([(705,275),(705,300),(185,300),(185,345)])
label("CLAIMS REVIEWER",60,332,12,"Strong",TEAL)
for x,t,d in [(60,"Open queue","Select pending report"),(320,"Inspect","Check rules and sources"),(580,"Decide","Record outcome and reason")]:
    node(x,345,250,95,t,d,PALE)
link([(310,392),(320,392)])
link([(570,392),(580,392)])
link([(705,440),(705,464),(445,464),(445,485)])
node(270,485,350,75,"Workflow tracking","Recorded outcome and original findings",GOLD)
takeaway("The officer prepares and submits the assessment. The reviewer checks the findings and records a decision. Assessed claims leave the available list, and completed decisions are locked.")
finish()

begin(7,"Use case | Claims officer","CLM-1004  •  Front bumper damage after a low speed collision")
panel("Case facts",[("Policy","POLICY-5004, hatchback, moderate severity. Incident date 18 October 2026."),("Coverage","The training rule flags potential cover for review. Policy conditions and exclusions still apply."),("Evidence","The offline case study found no missing mandatory items. Conditional evidence may still be requested.")])
node(60,155,350,85,"1  Select CLM-1004","Inspect the claim and policy details",BLUE)
node(480,155,350,85,"2  Run assessment","Apply coverage and estimate rules",PALE)
link([(410,197),(480,197)])
link([(655,240),(655,261),(235,261),(235,282)])
node(60,282,350,85,"3  Inspect draft","Expand evidence, estimate and citations",PALE)
node(480,282,350,85,"4  Send for review","Save the request in the review queue",BLUE)
link([(410,325),(480,325)])
link([(655,367),(655,390),(445,390),(445,412)])
node(270,412,350,90,"Handoff complete","Claim removed from available dropdown",GOLD)
rect(60,520,770,40,HexColor("#FFFFFF"),BORDER)
label("Expected result  •  A saved draft awaiting a human decision",75,545,15,"Strong",TEAL)
takeaway("For CLM-1004, the officer checks the policy, evidence and estimate before submitting the draft. An unsubmitted draft can be reopened, but the claim cannot be assessed again.")
finish()

begin(8,"Use case | Claims reviewer","Review the CLM-1004 assessment and confirm the recorded outcome")
panel("Decision options",[("Approve","Accept the preliminary assessment for the review record."),("Override","Record a different reviewer decision with a required reason."),("Request information","Mark the assessment as needing information. CLM-1003 provides a missing evidence example.")])
node(60,155,350,85,"1  Open review queue","Select the submitted request",BLUE)
node(480,155,350,85,"2  Inspect findings","Check policy, evidence and estimate",PALE)
link([(410,197),(480,197)])
link([(655,240),(655,261),(235,261),(235,282)])
node(60,282,350,85,"3  Record decision","Choose approve, override or request information",GOLD)
node(480,282,350,85,"4  Resume graph","Save the decision and review event",BLUE)
link([(410,325),(480,325)])
link([(655,367),(655,390),(445,390),(445,412)])
node(270,412,350,90,"5  Check tracking","Reviewer Approved appears after approval",PALE)
rect(60,520,770,40,HexColor("#FFFFFF"),BORDER)
label("Original coverage result remains available in the assessment details.",75,545,15,"Strong",TEAL)
takeaway("The reviewer inspects the submitted report and records a decision. Tracking shows the review outcome while keeping the original coverage result in the assessment details.")
finish()
c.save()
print(OUT)
