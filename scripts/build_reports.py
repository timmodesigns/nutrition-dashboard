import json, subprocess, re, os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
html=open("index.html",encoding="utf-8").read()
m=re.search(r"const days=(\[.*?\]);let tab=",html,re.S)
if not m: raise RuntimeError("Could not locate daily data")
js="const days="+m.group(1)+";console.log(JSON.stringify(days));"
days=json.loads(subprocess.check_output(["node","-e",js],text=True))
styles=getSampleStyleSheet()
for d in days:
    date=d["date"]
    day,rest=date.split(", ",1)
    month,dd,year=rest.replace(",","").split()
    filename=f"{day}_{month}{dd}_{year}.pdf"
    doc=SimpleDocTemplate(filename,pagesize=landscape(letter),leftMargin=32,rightMargin=32,topMargin=28,bottomMargin=28)
    elements=[Paragraph("Nutrition & Activity | "+date,styles["Title"]),Spacer(1,12)]
    summary=[["Metric","Total","Goal"],["Calories",str(d["calories"])+" kcal","2,350 kcal"],["Protein",str(d["protein"])+" g","180 g"],["Carbs",str(d["carbs"])+" g","170 g"],["Fat",str(d["fat"])+" g","67 g"],["Fiber",str(d["fiber"])+" g","30-35 g"]]
    def addtable(rows,widths):
        t=Table(rows,colWidths=widths,repeatRows=1,hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#14253c")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f1f5f8")]),("FONTSIZE",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),5),("TOPPADDING",(0,0),(-1,-1),5)]))
        elements.append(t)
    addtable(summary,[150,150,150])
    elements.extend([Spacer(1,14),Paragraph("Food diary (Pacific Time)",styles["Heading2"])])
    rows=[["Time","Food / drink","Kcal","Protein","Carbs","Fat","Fiber"]]+[[str(x[0]),Paragraph(str(x[1]),styles["BodyText"]),str(x[2])]+[str(v)+"g" if v is not None else "—" for v in (x[3:7] if len(x)>=7 else [None]*4)] for x in d["foods"]]
    addtable(rows,[100,310,55,60,55,55,55])
    elements.extend([Spacer(1,12),Paragraph("Activity",styles["Heading2"])])
    addtable([["Workout","Tennis","Stretching","Steps","Weight"],[str(d["workout"]),str(d["tennis"]),str(d["stretch"]),str(d["steps"]) if d["steps"] is not None else "Not recorded",str(d["weight"])]],[145,110,155,100,180])
    elements.extend([Spacer(1,10),Paragraph("Nutrition values are estimates. Totals may differ from individual food entries due to rounding.",styles["Normal"])])
    doc.build(elements)
    print(filename)
