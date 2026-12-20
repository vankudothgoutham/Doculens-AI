"""Generate independent evaluation fixtures and ground truth without API calls."""
import csv
from pathlib import Path
import pymupdf as p

root=Path(__file__).resolve().parents[1]
out=root/"test_documents"/"extended"
out.mkdir(parents=True,exist_ok=True)

def image_page(source, target, rotation=0):
    image=source.get_pixmap(matrix=p.Matrix(2,2),alpha=False).tobytes("png")
    target.insert_image(target.rect,stream=image,rotate=rotation)

def heading(page,text):
    page.insert_text((40,45),text,fontsize=17)

def grid(page, xs, ys, values, skip=()):
    for r in range(len(ys)-1):
        for c in range(len(xs)-1):
            if (r,c) in skip: continue
            page.draw_rect(p.Rect(xs[c],ys[r],xs[c+1],ys[r+1]),color=(.2,.3,.4))
            value=values.get((r,c),"")
            if value: page.insert_text((xs[c]+6,ys[r]+17),value,fontsize=10)

# The header is a single rectangle spanning two columns; the region cell spans two rows.
with p.open() as doc:
    page=doc.new_page()
    heading(page,"Harbor output")
    page.draw_rect(p.Rect(40,70,340,100))
    page.insert_text((48,89),"Output (tonnes)")
    page.draw_rect(p.Rect(40,100,140,160))
    page.insert_text((46,119),"East")
    grid(page,[140,240,340],[100,130,160],{(0,0):"May 12",(0,1):"June 16",(1,0):"July 18",(1,1):"Aug 20"})
    page=doc.new_page()
    heading(page,"Harbor output continued")
    grid(page,[40,140,240,340],[70,100,130],{(0,0):"Region",(0,1):"May",(0,2):"June",(1,0):"West",(1,1):"8",(1,2):"10"})
    doc.save(out/"harbor_tables.pdf")

# All labels and chart marks are embedded in a raster image.
with p.open() as source, p.open() as doc:
    page=source.new_page(width=500,height=400)
    heading(page,"Station flow")
    for x,label in [(40,"Intake"),(200,"Filter"),(360,"Tank")]:
        page.draw_rect(p.Rect(x,130,x+100,180))
        page.insert_text((x+12,158),label,fontsize=14)
    page.draw_line((140,155),(200,155),width=2)
    page.draw_line((200,155),(190,150),width=2)
    page.draw_line((300,155),(360,155),width=2)
    page.draw_line((360,155),(350,150),width=2)
    target=doc.new_page(width=500,height=400)
    image_page(page,target)
    page=source.new_page(width=500,height=400)
    heading(page,"Monthly output (kg)")
    for x,h,label in [(60,60,"A 12"),(180,100,"B 20"),(300,140,"C 28")]:
        page.draw_rect(p.Rect(x,300-h,x+55,300),fill=(.2,.5,.8))
        page.insert_text((x,320),label)
    target=doc.new_page(width=500,height=400)
    image_page(page,target)
    page=source.new_page(width=500,height=400)
    heading(page,"Cooling loop")
    for x,label in [(40,"Pump"),(200,"Radiator"),(360,"Return")]:
        page.draw_rect(p.Rect(x,130,x+100,180))
        page.insert_text((x+12,158),label,fontsize=14)
    page.draw_line((140,155),(200,155),width=2)
    page.draw_line((200,155),(190,150),width=2)
    page.draw_line((300,155),(360,155),width=2)
    page.draw_line((360,155),(350,150),width=2)
    target=doc.new_page(width=500,height=400)
    image_page(page,target)
    doc.save(out/"station_images.pdf")

with p.open() as source, p.open() as doc:
    page=doc.new_page()
    heading(page,"Reservoir record")
    page.insert_text((40,85),"North tank holds 45 litres.")
    target=doc.new_page()
    target.insert_text((40,50),"South tank holds 30 litres.")
    scan=source.new_page()
    scan.insert_text((50,70),"South tank reserve is 12 litres.",fontsize=16)
    target=doc.new_page()
    image_page(scan,target,90)
    doc.save(out/"mixed_reservoir.pdf")

cases=[
("harbor_tables.pdf","What unit is output measured in?","tonnes","1","table"),
("harbor_tables.pdf","What is East output in June?","16 tonnes","1","table"),
("harbor_tables.pdf","What is East output in August?","20 tonnes","1","table"),
("harbor_tables.pdf","What is West output in May?","8 tonnes","2","table"),
("harbor_tables.pdf","How much greater is East than West output in June?","6 tonnes","1,2","numerical"),
("harbor_tables.pdf","What is combined May output for East and West?","20 tonnes","1,2","cross-page"),
("station_images.pdf","What component follows Intake?","Filter","1","diagram"),
("station_images.pdf","What component follows Filter?","Tank","1","diagram"),
("station_images.pdf","Which station has the highest output?","C","2","chart"),
("station_images.pdf","What follows Radiator in the cooling loop?","Return","3","diagram"),
("station_images.pdf","How much does C exceed A?","16 kg","2","numerical"),
("mixed_reservoir.pdf","What does the South reserve hold?","12 litres","3","scan"),
("mixed_reservoir.pdf","How many litres do North and South tanks hold combined?","75 litres","1,2","numerical"),
("mixed_reservoir.pdf","What is the reservoir owner name?","","","insufficient"),
]
with (root/"evaluation/extended_cases.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f)
    w.writerow(["Test ID","Document","Question","Expected answer","Expected source pages","Category","Actual answer","Actual source pages","Supporting evidence","Evidence status","Pass/Fail","Latency","Estimated cost","Failure reason"])
    for i,(doc,q,a,pages,cat) in enumerate(cases,1):
        w.writerow([i,doc,q,a,pages,cat,"","","","","Not Evaluated","","","Live evaluation not authorized"])
