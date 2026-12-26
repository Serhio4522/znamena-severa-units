from pathlib import Path
import base64, html, json
import xml.etree.ElementTree as ET
IDS = ("hero_mag", "hero_paladin", "hero_luchnik", "hero_skelet")
def make_hero_page(art, page_name):
    d=ET.Element("diagram", {"name":page_name,"id":"v7_heroes"})
    gm=ET.SubElement(d,"mxGraphModel",{"dx":"1240","dy":"845","grid":"1","gridSize":"10","guides":"1","tooltips":"1","connect":"1","arrows":"1","fold":"1","page":"1","pageScale":"1","pageWidth":"1290","pageHeight":"580","math":"0","shadow":"0"})
    rt=ET.SubElement(gm,"root")
    ET.SubElement(rt,"mxCell",{"id":"0"}); ET.SubElement(rt,"mxCell",{"id":"1","parent":"0"})
    def cell(value,style,x,y,w,h):
        c=ET.SubElement(rt,"mxCell",{"id":"c"+str(len(rt)),"parent":"1","value":value,"style":style,"vertex":"1"})
        ET.SubElement(c,"mxGeometry",{"as":"geometry","x":str(x),"y":str(y),"width":str(w),"height":str(h)})
    cell("Герои • версия 1.8","text;html=1;align=center;fontSize=26;fontStyle=1;fontColor=#1A202C;",30,20,1230,48)
    cell("Четыре уникальных героя. У каждого собственный спрайт и иконка; ветки развития пока не добавлены.","text;html=1;align=center;fontSize=14;fontColor=#4A5568;whiteSpace=wrap;",30,72,1230,36)
    colors=[("#F3E8FF","#7C3AED"),("#EEF4FF","#2B6CB0"),("#F0FFF4","#2F855A"),("#E9EEF2","#4A5568")]
    for i,ident in enumerate(IDS):
        m=json.loads((art/"sheets"/(ident+".json")).read_text(encoding="utf8"))
        b=(art/"idle64"/(ident+".png")).read_bytes()
        img=base64.b64encode(b).decode()
        value=("<div style='text-align:center'><b style='font-size:20px'>"+html.escape(m["name"])+"</b><br><br><img style='image-rendering:pixelated' width='192' height='192' src='data:image/png;base64,"+img+"'><br><b style='color:#C05621'>БЕТА</b><br><br><div style='font-size:13px;line-height:1.4'>"+html.escape(m["look"])+"</div></div>")
        fill,stroke=colors[i]
        cell(value,"rounded=1;html=1;whiteSpace=wrap;align=center;verticalAlign=top;spacing=14;arcSize=5;fillColor="+fill+";strokeColor="+stroke+";strokeWidth=2;",30+i*312,125,294,390)
    return d

# ---------- страницы 20–23: заготовки веток главных героев. Автор заполняет их сам в draw.io, поэтому здесь только рамки и стрелки
BLANKS = [("hero_mag","Маг","20. Маг (заготовка)","v8_hero_mag"), ("hero_paladin","Паладин","21. Паладин (заготовка)","v8_hero_paladin"),
          ("hero_luchnik","Лучник","22. Лучник (заготовка)","v8_hero_luchnik"), ("hero_skelet","Скелет","23. Скелет (заготовка)","v8_hero_skelet")]
COL = {"hero_mag":("#F3E8FF","#7C3AED"),"hero_paladin":("#EEF4FF","#2B6CB0"),"hero_luchnik":("#F0FFF4","#2F855A"),"hero_skelet":("#E9EEF2","#4A5568")}
def make_blank_page(art, ident, name, page_name, pid):
    import re
    W,H,GX,GY,X0,Y0=300,190,80,50,30,130
    n=[int(v) for v in re.search(ident+r"=dict\(.*?stats=\[\(([^)]*)\)",(art/"heroes.py").read_text(encoding="utf8"),re.S)[1].split(",")]
    fill,stroke=COL[ident]; width=X0*2+5*W+4*GX; height=Y0+3*H+2*GY+90
    d=ET.Element("diagram",{"name":page_name,"id":pid})
    gm=ET.SubElement(d,"mxGraphModel",{"dx":"1240","dy":"845","grid":"1","gridSize":"10","guides":"1","tooltips":"1","connect":"1","arrows":"1","fold":"1","page":"1","pageScale":"1","pageWidth":str(width),"pageHeight":str(height),"math":"0","shadow":"0"})
    rt=ET.SubElement(gm,"root"); ET.SubElement(rt,"mxCell",{"id":"0"}); ET.SubElement(rt,"mxCell",{"id":"1","parent":"0"})
    def cell(cid,value,style,x,y,w,h):
        c=ET.SubElement(rt,"mxCell",{"id":cid,"parent":"1","value":value,"style":style,"vertex":"1"})
        ET.SubElement(c,"mxGeometry",{"as":"geometry","x":str(x),"y":str(y),"width":str(w),"height":str(h)})
    text="text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;fontFamily=Helvetica;"
    cell("t0",html.escape(name)+": три ветки главного героя",text+"fontSize=24;fontStyle=1;fontColor=#1A202C;",X0,20,width-2*X0,36)
    cell("t1","Рамки пустые: их заполняет автор. Двойной щелчок по рамке открывает текст, стрелки уже стоят и двигаются вместе с рамками.",text+"fontSize=13;fontColor=#4A5568;",X0,58,width-2*X0,24)
    for t in range(5): cell(f"h{t}","Начало" if t==0 else f"Тир {t}",text+"fontSize=13;fontStyle=1;fontColor=#4A5568;",X0+t*(W+GX),94,W,24)
    img=base64.b64encode((art/"idle64"/(ident+".png")).read_bytes()).decode()
    box="rounded=1;html=1;whiteSpace=wrap;verticalAlign=top;arcSize=5;fontFamily=Helvetica;fontColor=#1A202C;"
    HR=H+90; mid=Y0+H+GY+H/2
    cell("root",f"<b style='font-size:18px'>{html.escape(name)}</b><br><font style='font-size:12px'>ОЗ <b>{n[0]}</b> · Атк <b>{n[1]}</b> · Брн <b>{n[2]}</b> · Иниц <b>{n[3]}</b></font><br><br>"
         f"<img style='image-rendering:pixelated' width='160' height='160' src='data:image/png;base64,{img}'>",box+f"align=center;spacing=10;fillColor={fill};strokeColor={stroke};strokeWidth=2.5;",X0,round(mid-HR/2),W,HR)
    empty=("<div style='text-align:center'><b style='font-size:18px'>?</b></div><div style='text-align:center;font-size:12px'>ОЗ — · Атк — · Брн — · Иниц —</div><hr size='1'>"
           "<div style='font-size:12px'><b>Способность:</b> </div><div style='font-size:12px'><br></div><div style='font-size:12px'><b>Описание:</b> </div>")
    for r in range(3):
        for t in range(1,5): cell(f"b{r+1}t{t}",empty,box+f"align=left;spacing=10;dashed=1;fillColor=#FFFFFF;strokeColor={stroke};strokeWidth=1.5;",X0+t*(W+GX),Y0+r*(H+GY),W,H)
    for r in range(3):
        for t in range(1,5):
            e=ET.SubElement(rt,"mxCell",{"id":f"e{r+1}t{t}","parent":"1","value":"","edge":"1","source":"root" if t==1 else f"b{r+1}t{t-1}","target":f"b{r+1}t{t}",
                "style":f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={stroke};strokeWidth=2;endArrow=block;endFill=1;endSize=6;exitX=1;exitY=0.5;entryX=0;entryY=0.5;"})
            ET.SubElement(e,"mxGeometry",{"as":"geometry","relative":"1"})
    return d
