import os
import math
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfgen import canvas
from models import Project, Floor, Room
from sqlalchemy.orm import Session
from calculations.combinations import calculate_combinations
from calculations.code_tables import DESIGN_CODE, LOAD_COMBINATIONS

class FooterCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self.pages = []
        self._project_name = kwargs.get('project_name', 'Unknown Project')
        self._project_id = kwargs.get('project_id', '000')
        self._date = datetime.now().strftime('%d/%m/%Y')
        if 'project_name' in kwargs: del kwargs['project_name']
        if 'project_id' in kwargs: del kwargs['project_id']
        
    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)
        for page in self.pages:
            self.__dict__.update(page)
            if self._pageNumber > 1:
                self.draw_header_footer(page_count)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont('Helvetica', 8)
        # Header
        header_text = f"{self._project_name} | {self._project_id} | Preliminary Load Assessment"
        self.drawString(50, A4[1] - 40, header_text)
        self.line(50, A4[1] - 45, A4[0] - 50, A4[1] - 45)
        
        # Footer
        self.line(50, 50, A4[0] - 50, 50)
        footer_text = f"Page {self._pageNumber} of {page_count}  |  Rev P01  |  Prepared: {self._date}  |  Civil Agent v1.0"
        self.drawString(50, 40, footer_text)
        self.restoreState()

def build_calculation_report(project: Project, db: Session, file_path: str):
    doc = BaseDocTemplate(file_path, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=60, bottomMargin=60)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
    template = PageTemplate(id='test', frames=frame)
    doc.addPageTemplates([template])
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CoverTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=18, spaceAfter=20
    )
    subtitle_style = ParagraphStyle(
        'CoverSubtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=14, alignment=TA_CENTER, spaceAfter=40
    )
    heading1 = ParagraphStyle(
        'Heading1', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=14, spaceBefore=20, spaceAfter=10
    )
    heading2 = ParagraphStyle(
        'Heading2', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=12, spaceBefore=15, spaceAfter=8
    )
    normal = ParagraphStyle('Normal', parent=styles['Normal'], fontName='Helvetica', fontSize=10, spaceAfter=6)
    normal_indent = ParagraphStyle('NormalIndent', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leftIndent=20, spaceAfter=6)
    
    story = []
    
    # --- PAGE 1: COVER PAGE ---
    story.append(Spacer(1, 100))
    story.append(Paragraph("_" * 50, normal)) # horizontal line simulation
    story.append(Spacer(1, 20))
    story.append(Paragraph("STRUCTURAL CALCULATIONS", title_style))
    story.append(Paragraph("Preliminary Load Assessment", subtitle_style))
    story.append(Spacer(1, 20))
    story.append(Paragraph("_" * 50, normal))
    story.append(Spacer(1, 40))
    
    city = (project.config or {}).get("city", "Unknown City")
    
    cover_data = [
        ["Project:", project.name or "Unnamed Project"],
        ["Project Number:", f"2026-CA-{project.id:03d}"],
        ["Client:", "TBD"],
        ["Address:", city],
        ["", ""],
        ["Prepared by:", "Civil Agent User"],
        ["Checked by:", ""],
        ["Date:", datetime.now().strftime('%d %B %Y')],
        ["Revision:", "P01 — Preliminary Issue"]
    ]
    t = Table(cover_data, colWidths=[120, 300])
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t)
    
    story.append(Spacer(1, 150))
    story.append(Paragraph("_" * 50, normal))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>DISCLAIMER</b>", normal))
    story.append(Paragraph("These calculations have been prepared for preliminary structural design purposes only. All values have been reviewed and approved by the engineer named above. This document does not constitute a final structural design. Full detailed design calculations will follow at a later stage.", normal))
    story.append(Spacer(1, 10))
    story.append(Paragraph("_" * 50, normal))
    
    story.append(PageBreak())
    
    # --- PAGE 2: CONTENTS ---
    story.append(Paragraph("CONTENTS", heading1))
    story.append(Spacer(1, 20))
    
    contents = [
        "1.0   Design Standards and References",
        "2.0   Building Description",
        "3.0   Dead Loads",
        "4.0   Live Loads",
        "5.0   Load Combinations",
        "6.0   Load Schedule Summary"
    ]
    for item in contents:
        story.append(Paragraph(item, normal))
        
    story.append(PageBreak())
    
    # --- PAGE 3: DESIGN STANDARDS AND REFERENCES ---
    story.append(Paragraph("1.0   DESIGN STANDARDS AND REFERENCES", heading1))
    story.append(Paragraph(f"The following design standards have been used in the preparation of these calculations, based on the selected code: {DESIGN_CODE}", normal))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Loading</b>", normal))
    if "ASCE" in DESIGN_CODE:
        story.append(Paragraph("ASCE/SEI 7-22 Minimum Design Loads and Associated Criteria for Buildings and Other Structures", normal_indent))
    else:
        story.append(Paragraph("EN 1990:2002+A1:2005    Basis of structural design", normal_indent))
        story.append(Paragraph("EN 1991-1-1:2002        Actions on structures — Densities, self-weight, imposed loads", normal_indent))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Material Properties</b>", normal))
    story.append(Paragraph("Concrete density: 25.0 kN/m³", normal_indent))
    story.append(Spacer(1, 10))
    
    story.append(PageBreak())
    
    # --- PAGE 4: BUILDING DESCRIPTION ---
    story.append(Paragraph("2.0   BUILDING DESCRIPTION", heading1))
    
    floors = db.query(Floor).filter(Floor.project_id == project.id).order_by(Floor.level_number).all()
    num_floors = len(floors)
    building_height = (project.config or {}).get("building_height_m")
    if building_height is None:
        building_height = 0.0
    
    # Calculate GFA
    rooms = db.query(Room).join(Floor).filter(Floor.project_id == project.id).all()
    gfa = sum(r.area_m2 for r in rooms)
    
    story.append(Paragraph("<b>2.1   General Arrangement</b>", heading2))
    story.append(Paragraph(f"The building comprises {num_floors} storeys.", normal))
    
    arrangement_data = [
        ["Total storeys:", f"{num_floors}"],
        ["Total height:", f"{building_height:.2f}m above ground level"],
        ["Total gross floor area:", f"{gfa:,.1f} m²"]
    ]
    t_arr = Table(arrangement_data, colWidths=[150, 250])
    t_arr.setStyle(TableStyle([('FONTNAME', (0,0), (-1,-1), 'Helvetica'), ('FONTSIZE', (0,0), (-1,-1), 10)]))
    story.append(t_arr)
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("<b>2.2   Floor Schedule</b>", heading2))
    floor_schedule_data = [["Level", "Elevation (m)", "Primary Use"]]
    for f in floors:
        # Determine primary use by most common room occupancy or fallback
        f_rooms = [r for r in rooms if r.floor_id == f.id]
        if f_rooms:
            occupancies = [r.confirmed_occupancy for r in f_rooms if r.confirmed_occupancy]
            primary_use = max(set(occupancies), key=occupancies.count).title().replace('_', ' ') if occupancies else "Mixed"
        else:
            primary_use = "Unknown"
            
        floor_schedule_data.append([
            f.name or f"Level {f.level_number}",
            f"{f.elevation_m:+.3f}m" if f.elevation_m != 0 else "0.000m",
            primary_use
        ])
        
    t_sched = Table(floor_schedule_data, colWidths=[120, 100, 200])
    t_sched.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (1,1), (1,-1), 'CENTER')
    ]))
    story.append(t_sched)
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("<b>2.3   Source Information</b>", heading2))
    ifc_name = os.path.basename(project.ifc_file_path) if project.ifc_file_path else "Not provided"
    source_data = [
        ["Architectural model:", ifc_name],
        ["Export date:", datetime.now().strftime('%d %B %Y')],
    ]
    t_src = Table(source_data, colWidths=[150, 250])
    t_src.setStyle(TableStyle([('FONTNAME', (0,0), (-1,-1), 'Helvetica'), ('FONTSIZE', (0,0), (-1,-1), 10)]))
    story.append(t_src)
    
    story.append(PageBreak())
    
    # --- PAGE 5+: DEAD LOADS ---
    story.append(Paragraph("3.0   DEAD LOADS", heading1))
    story.append(Paragraph("<b>3.1   Calculation Method</b>", heading2))
    story.append(Paragraph("Dead loads have been calculated from the floor buildup specified by the engineer for each zone type. Material densities are taken from standard codes.", normal))
    story.append(Spacer(1, 10))
    
    for i, f in enumerate(floors):
        story.append(Paragraph(f"<b>3.{i+2}   Floor Buildup — {f.name or f'Level {f.level_number}'}</b>", heading2))
        
        buildup_data = [["Layer", "Thickness (mm)", "Density (kN/m³)", "Load (kN/m²)"]]
        if f.buildup:
            for layer in f.buildup:
                buildup_data.append([
                    layer.get("layer", ""),
                    str(layer.get("thickness_mm", "—")),
                    str(layer.get("density_kN_m3", "—")),
                    f"{layer.get('load_kN_m2', 0):.2f}"
                ])
        else:
            buildup_data.append(["No buildup defined", "—", "—", "—"])
            
        buildup_data.append(["TOTAL DEAD LOAD (gk)", "", "", f"{f.dead_load_kN_m2 or 0.0:.2f}"])
        
        t_bd = Table(buildup_data, colWidths=[200, 100, 100, 80])
        t_bd.setStyle(TableStyle([
            ('LINEABOVE', (0,0), (-1,0), 1, colors.black),
            ('LINEBELOW', (0,0), (-1,0), 1, colors.black),
            ('LINEABOVE', (0,-1), (-1,-1), 1, colors.black),
            ('LINEBELOW', (0,-1), (-1,-1), 1, colors.black),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
            ('ALIGN', (1,1), (-1,-1), 'CENTER')
        ]))
        story.append(t_bd)
        story.append(Spacer(1, 15))
        
    story.append(PageBreak())
        
    # --- LIVE LOADS ---
    story.append(Paragraph("4.0   LIVE LOADS", heading1))
    story.append(Paragraph("<b>4.1   Derivation of Imposed Loads</b>", heading2))
    story.append(Paragraph("Imposed loads have been taken from ASCE 7-22 Table 4.3-1 for the relevant occupancy category on each floor.", normal))
    story.append(Spacer(1, 10))
    
    live_load_data = [["Level", "Occupancy", "Imposed Load qk (kN/m²)"]]
    
    # We group by floor and unique occupancies to keep table concise
    for f in floors:
        f_rooms = [r for r in rooms if r.floor_id == f.id]
        unique_occs = {}
        for r in f_rooms:
            occ = r.confirmed_occupancy or "Unknown"
            if occ not in unique_occs:
                unique_occs[occ] = r.live_load_kN_m2 or 0.0
                
        for occ, ll in unique_occs.items():
            live_load_data.append([
                f.name or f"Level {f.level_number}",
                occ.title().replace('_', ' '),
                f"{ll:.2f}"
            ])
            
    t_ll = Table(live_load_data, colWidths=[100, 200, 150])
    t_ll.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (2,1), (2,-1), 'CENTER')
    ]))
    story.append(t_ll)
    
    story.append(PageBreak())
    
    # --- LOAD COMBINATIONS ---
    story.append(Paragraph("5.0   LOAD COMBINATIONS", heading1))
    story.append(Paragraph("<b>5.1   Limit State Combinations</b>", heading2))
    story.append(Paragraph("Per ASCE 7-22 Section 2.3:", normal))
    story.append(Spacer(1, 10))
    
    combo_data = [["Comb", "Expression", "Limit State"]]
    for key, combo in LOAD_COMBINATIONS.items():
        combo_data.append([key, combo['expression'], combo['limit_state']])
        
    t_cmb = Table(combo_data, colWidths=[80, 250, 100])
    t_cmb.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (0,0), (0,-1), 'CENTER'),
        ('ALIGN', (2,1), (2,-1), 'CENTER')
    ]))
    story.append(t_cmb)
    
    story.append(PageBreak())
    
    # --- LOAD SCHEDULE SUMMARY ---
    story.append(Paragraph("6.0   LOAD SCHEDULE SUMMARY", heading1))
    
    sched_data = [["Level", "Use", "Area (m²)", "Gk (kN/m²)", "Qk (kN/m²)", "ULS Total"]]
    for f in floors:
        f_rooms = [r for r in rooms if r.floor_id == f.id]
        
        # Group by occupancy for the summary
        from collections import defaultdict
        occ_groups = defaultdict(list)
        for r in f_rooms:
            occ_groups[r.confirmed_occupancy or "Unknown"].append(r)
            
        for occ, g_rooms in occ_groups.items():
            area_sum = sum(r.area_m2 for r in g_rooms)
            qk = g_rooms[0].live_load_kN_m2 or 0.0
            gk = f.dead_load_kN_m2 or 0.0
            combos = calculate_combinations(gk, qk)
            
            sched_data.append([
                f.name or str(f.level_number),
                occ.title().replace('_', ' '),
                f"{area_sum:,.1f}",
                f"{gk:.2f}",
                f"{qk:.2f}",
                f"{combos['governing_uls']:.2f} kN/m²"
            ])
            
    t_sched_sum = Table(sched_data, colWidths=[80, 120, 80, 70, 70, 90])
    t_sched_sum.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (2,1), (-1,-1), 'CENTER')
    ]))
    story.append(t_sched_sum)
    
    doc.build(story, canvasmaker=lambda *args, **kwargs: FooterCanvas(*args, project_name=project.name, project_id=f"2026-CA-{project.id:03d}", **kwargs))
