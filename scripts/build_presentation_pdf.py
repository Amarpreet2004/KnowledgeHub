"""Reformat the reviewer DOCX as a navigable landscape PDF."""
from pathlib import Path
from io import BytesIO
from xml.sax.saxutils import escape
import re
from docx import Document
from docx.text.paragraph import Paragraph as WordParagraph
from docx.table import Table as WordTable
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
import pypdfium2 as pdfium
from PIL import Image as PILImage, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf/KnowledgeHub_Project_Presentation.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)
QA = ROOT / 'tmp/pdfs'
QA.mkdir(parents=True, exist_ok=True)
for name, file in [('Segoe','segoeui.ttf'), ('SegoeBold','segoeuib.ttf')]:
    pdfmetrics.registerFont(TTFont(name, 'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('Segoe', normal='Segoe', bold='SegoeBold', italic='Segoe', boldItalic='SegoeBold')
navy, teal, blue = map(HexColor, ['#173443','#087F80','#246BB0'])
styles = {
 'title': ParagraphStyle('title',fontName='SegoeBold',fontSize=28,leading=34,textColor=navy,spaceAfter=12),
 'sub': ParagraphStyle('sub',fontName='Segoe',fontSize=14,leading=20,textColor=HexColor('#526A77'),spaceAfter=14),
 'body': ParagraphStyle('body',fontName='Segoe',fontSize=11,leading=14,textColor=navy,spaceAfter=6),
 'head': ParagraphStyle('head',fontName='SegoeBold',fontSize=14,leading=19,textColor=teal,spaceBefore=8,spaceAfter=7,keepWithNext=True),
 'cell': ParagraphStyle('cell',fontName='Segoe',fontSize=10.5,leading=14,textColor=navy),
 'tip': ParagraphStyle('tip',fontName='Segoe',fontSize=11,leading=16,textColor=teal,backColor=HexColor('#E5F3F0'),borderPadding=9,spaceBefore=10,spaceAfter=12),
}
def clean(s):
    return s.replace('\u2011','-').replace('\u2013','-').replace('\u2014','-').replace('   Related section','')
def para(s,kind='body'):
    return Paragraph(escape(clean(s)).replace('\n','<br/>'), styles[kind])

class Guide(SimpleDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f,Paragraph) and f.style.name=='title':
            key='section-'+str(self.seq.nextf('section'))
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f.getPlainText(),key,0,False)
            self.notify('TOCEntry',(0,f.getPlainText(),self.page,key))

def footer(c,doc):
    c.setFont('Segoe',9)
    c.setFillColor(HexColor('#526A77'))
    c.drawString(45,22,'KnowledgeHub | Project review and presentation')
    c.drawRightString(955,22,str(doc.page))
    if doc.page>1:
        c.setFillColor(blue)
        c.drawRightString(900,22,'Contents')
        c.linkRect('', 'contents', (845,17,904,33), relative=0, thickness=0)

def flow(labels):
    d=Drawing(900,120)
    gap=26
    w=(900-gap*(len(labels)-1))/len(labels)
    for i,(title,sub) in enumerate(labels):
        x=i*(w+gap)
        d.add(Rect(x,25,w,82,rx=9,ry=9,fillColor=HexColor('#E8F2FC' if i%2==0 else '#E5F3F0'),strokeColor=HexColor('#B9D4E4')))
        d.add(String(x+w/2,79,title,fontName='SegoeBold',fontSize=12,textAnchor='middle',fillColor=navy))
        for j,line in enumerate(sub.split('|')):
            d.add(String(x+w/2,59-j*15,line,fontName='Segoe',fontSize=10,textAnchor='middle',fillColor=navy))
        if i<len(labels)-1:
            d.add(Line(x+w,65,x+w+gap-5,65,strokeColor=blue,strokeWidth=1.5))
            d.add(Polygon([x+w+gap-5,65,x+w+gap-11,69,x+w+gap-11,61],fillColor=blue,strokeColor=blue))
    return d

story=[para('KnowledgeHub Claims Assessment','title'),para('A visual project guide for reviewers','sub'),
para('Follow a claim from structured facts and policy research to a recorded human decision. The detailed documentation follows the presentation overview.'),
flow([('Claims officer','Select a claim|Prepare assessment'),('Assessment workflow','Rules and specialists|Evidence and sources'),('Human reviewer','Inspect the report|Record a decision'),('Workflow history','Decision and reason|Original rule results')]),
para('What the application delivers','head'),
para('Claim lookup and assessment, policy-date and coverage checks, evidence checklists, indicative repair estimates, source-grounded chat, explicit review handoff and durable workflow history.'),
para('Presentation route','head'),para('Start with the workflow overview, demonstrate CLM-1004, then use the clickable contents to answer questions about architecture, RAG, memory, APIs and technology choices.'),
para('The supplied claims and policy wording are training data. Assessments support a human decision and do not authorise settlement.','tip'),PageBreak()]
toc=TableOfContents()
toc.levelStyles=[ParagraphStyle('toc',fontName='Segoe',fontSize=11,leading=17,textColor=navy,leftIndent=0,firstLineIndent=0,spaceBefore=2)]
story += [Paragraph('<a name="contents"/>Contents', styles['title']),para('Click a section or use the PDF bookmarks. Every page has a return link.','sub'),toc,PageBreak()]
story += [para('The current claim lifecycle','title'),para('The officer prepares the assessment and the reviewer records the outcome.','sub'),
flow([('Available claims','Dropdown or ID lookup'),('Saved draft','Assessment runs once'),('Pending review','Explicit officer handoff'),('Decision recorded','Approve or override|Request information')]),
para('A claim leaves the available list after assessment. An unsubmitted draft can be reopened for handoff. The API blocks repeat assessments and changes to completed review decisions.'),
para('How to explain the approved summary','head'),para('Workflow tracking shows Reviewer Approved as the recorded outcome. Original coverage findings remain available in a separate collapsed panel because they describe the rule result before human review.'),
para('Reset a local demonstration','head'),para('The sidebar reset button asks for RESET confirmation. It clears assessments, review decisions and graph checkpoints while preserving claim source files and the Chroma index. Active work blocks reset.'),
para('Show the dropdown, submit one draft, record a decision, then verify that the claim cannot be assessed again.','tip'),PageBreak()]
source=Document(ROOT/'docs/KnowledgeHub_Reviewer_Guide.docx')
pending_section=False
for el in source.element.body:
    tag=el.tag.rsplit('}',1)[-1]
    if tag=='p':
        p=WordParagraph(el,source)
        text=p.text.strip()
        if re.match(r'^\d{2}\s+/',text):
            if story and not isinstance(story[-1],PageBreak): story.append(PageBreak())
            pending_section=True
            continue
        if text:
            if pending_section:
                story.append(para(text,'title')); pending_section=False
            elif text.startswith('Jump to'): continue
            elif text.startswith('Present it this way'):
                story.append(para(text.replace('Present it this way','Presenter cue'),'tip'))
            else:
                style=p.style.name
                kind='head' if style.startswith('Heading') else 'sub' if style=='Subtitle' else 'body'
                story.append(para(text,kind))
        for blip in el.xpath('.//a:blip'):
            rid=blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
            data=source.part.related_parts[rid].blob
            im=PILImage.open(BytesIO(data)); w,h=im.size
            scale=min(900/w,160/h)
            story.append(Image(BytesIO(data),width=w*scale,height=h*scale))
            story.append(Spacer(1,8))
    elif tag=='tbl':
        table=WordTable(el,source)
        if table.cell(0,0).text == 'Pages':
            continue
        rows=[[para(cell.text.replace('API permits assessment', 'Reviewer inspects submitted drafts'),'cell') for cell in row.cells] for row in table.rows]
        if rows:
            t=Table(rows,colWidths=[900/len(rows[0])]*len(rows[0]),repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#DDECF6')),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,HexColor('#F2F7FA')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),1,HexColor('#B9D4E4'))]))
            story.extend([t,Spacer(1,12)])
doc=Guide(str(OUT),pagesize=(1000,625),leftMargin=50,rightMargin=50,topMargin=35,bottomMargin=48,title='KnowledgeHub Project Presentation',author='KnowledgeHub')
doc.multiBuild(story,onFirstPage=footer,onLaterPages=footer)
pdf=pdfium.PdfDocument(OUT)
thumbs=[]
for i,page in enumerate(pdf):
    im=page.render(scale=1.1).to_pil()
    im.save(QA/f'presentation-{i+1:02}.png')
    thumb=im.copy(); thumb.thumbnail((400,250)); thumbs.append(thumb)
for offset in range(0,len(thumbs),12):
    sheet=PILImage.new('RGB',(1200,4*275),'#ccd6dc')
    draw=ImageDraw.Draw(sheet)
    for j,im in enumerate(thumbs[offset:offset+12]):
        x=(j%3)*400; y=(j//3)*275
        sheet.paste(im,(x,y)); draw.text((x+8,y+251),str(offset+j+1),fill='black')
    sheet.save(QA/f'contact-{offset//12+1}.png')
print(f'Created {OUT} with {len(pdf)} pages')

