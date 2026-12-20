"""Generate original evaluation PDFs and pending questions without API calls."""
import csv
from pathlib import Path
import pymupdf as p

root=Path(__file__).resolve().parents[1]
out=root/"test_documents"
out.mkdir(exist_ok=True)
doc=p.open()
def page(title, lines):
    pg=doc.new_page()
    pg.insert_text((45,45),title,fontsize=19)
    for i,line in enumerate(lines): pg.insert_text((45,85+24*i),line,fontsize=12)
    return pg
pg=page("Orion annual review",["Orion operates three regional hubs.","The pilot began in March.","The project owner is Mira."])
pg.insert_text((310,85),"The second phase starts in July.",fontsize=11)
pg=page("Revenue table",["Fiscal year 2025 - INR lakhs","Quarter     North     South     Total","Q1              4             6          10","Q2              7             8          15"])
pg.draw_rect(p.Rect(40,65,400,78))
pg=page("Revenue table continued",["Fiscal year 2025 - INR lakhs","Quarter     North     South     Total","Q3              9             9          18","Q4             11            13         24"])
pg=page("Figure 1: Revenue",["Quarterly revenue (INR lakhs)"])
for i,v in enumerate([10,15,18,24]):
    x=70+i*95
    pg.draw_rect(p.Rect(x,420-v*10,x+48,420),color=(0.2,0.4,0.8),fill=(0.2,0.4,0.8))
    pg.insert_text((x,440),f"Q{i+1}: {v}")
pg=page("Figure 2: Trend",["Monthly demand in units"])
pts=[(60,350),(160,290),(260,320),(360,190)]
for i in range(3): pg.draw_line(pts[i],pts[i+1],color=(0,0.4,0.7),width=3)
for (x,y),label in zip(pts,["Jan 20","Feb 26","Mar 23","Apr 42"]): pg.insert_text((x,y-8),label)
pg=page("Figure 3: Allocation",["Budget split: research 50%, operations 30%, support 20%."])
pg.draw_sector if False else None
import math
center=(200,300); angle=0
for fraction,color in [(0.5,(.2,.5,.8)),(.3,(.2,.7,.4)),(.2,(.9,.6,.2))]:
    end=angle+fraction*2*math.pi
    points=[center]+[(center[0]+90*math.cos(angle+(end-angle)*j/40),center[1]+90*math.sin(angle+(end-angle)*j/40)) for j in range(41)]+[center]
    pg.draw_polyline(points,color=color,fill=color,closePath=True)
    angle=end
pg=page("Figure 4: Data flow",["Sensor sends readings to Gateway.","Gateway forwards readings to Analyzer.","Analyzer sends alerts to Operator."])
for i,label in enumerate(["Sensor","Gateway","Analyzer","Operator"]):
    x=40+i*130
    pg.draw_rect(p.Rect(x,220,x+100,270))
    pg.insert_text((x+8,248),label)
    if i<3: pg.draw_line((x+100,245),(x+130,245))
scan=p.open()
sp=scan.new_page()
sp.insert_text((50,70),"Archive scan: the reserve is 37 units.",fontsize=16)
pg=doc.new_page()
pg.insert_image(pg.rect,stream=sp.get_pixmap().tobytes("png"))
scan.close()
doc.save(out/"orion_review.pdf")
doc.close()
cases=[
("text","When did the pilot begin?","March","1"),
("text","Who owns the project?","Mira","1"),
("layout","When does phase two start?","July","1"),
("text","How many hubs exist?","3","1"),
("table","What was Q1 total?","10","2"),
("table","What was Q2 North revenue?","7","2"),
("table","What was Q3 South revenue?","9","3"),
("table","What was Q4 North revenue?","11","3"),
("multi-page","Which quarter had the highest revenue?","Q4","2,3"),
("multi-page","What was the annual total?","67","2,3"),
("chart","What does the Q4 bar show?","24","4"),
("chart","Which bar is smallest?","Q1","4"),
("chart","How much does Q4 exceed Q1?","14","4"),
("line","Which month has peak demand?","April","5"),
("line","What is March demand?","23","5"),
("line","Did demand fall from February to March?","Yes","5"),
("pie","Which budget category is largest?","Research","6"),
("pie","What share is support?","20%","6"),
("diagram","What receives readings from Sensor?","Gateway","7"),
("diagram","Who receives alerts?","Operator","7"),
("diagram","What comes after Gateway?","Analyzer","7"),
("scan","How large is the reserve?","37 units","8"),
("numerical","What is percentage growth from Q1 to Q4?","140%","2,3"),
("ambiguous","What is the best result?","",""),
("insufficient","What is the CEO salary?","","")]
fields=["Test ID","Document","Category","Question","Expected answer","Actual answer","Expected source pages","Actual source pages","Supporting evidence","Expected evidence status","Actual evidence status","Pass/Fail","Latency","Estimated cost","Failure reason"]
with (root/"evaluation"/"evaluation.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(fields)
    for i,(cat,q,a,pages) in enumerate(cases,1):
        w.writerow([i,"orion_review.pdf",cat,q,a,"",pages,"","", "Sufficient" if a else "Insufficient","","Pending","","","Live evaluation not run"])
