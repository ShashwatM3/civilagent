import os
from datetime import datetime
import xlsxwriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from sqlalchemy.orm import Session
from models import Project, Floor, Room
from calculations.combinations import calculate_combinations
from calculations.code_tables import DESIGN_CODE, LOAD_COMBINATIONS

def generate_excel(project: Project, db: Session) -> str:
    exports_dir = "exports"
    os.makedirs(exports_dir, exist_ok=True)
    file_path = os.path.join(exports_dir, f"Project_{project.id}_Load_Schedule.xlsx")
    
    workbook = xlsxwriter.Workbook(file_path)
    worksheet = workbook.add_worksheet("Load Schedule")
    
    header_format = workbook.add_format({'bold': True, 'bg_color': '#D3D3D3', 'border': 1})
    cell_format = workbook.add_format({'border': 1})
    
    headers = [
        "Floor Level", "Room Name", "Area (m2)", "Occupancy", 
        "Dead Load (kN/m2)", "Live Load (kN/m2)", "Governing ULS (kN/m2)", "Governing SLS (kN/m2)"
    ]
    
    for col_num, header in enumerate(headers):
        worksheet.write(0, col_num, header, header_format)
        
    floors = db.query(Floor).filter(Floor.project_id == project.id).order_by(Floor.level_number).all()
    
    row_num = 1
    for floor in floors:
        rooms = db.query(Room).filter(Room.floor_id == floor.id).order_by(Room.name).all()
        dead_load = floor.dead_load_kN_m2 or 0.0
        
        for room in rooms:
            live_load = room.live_load_kN_m2 or 0.0
            combos = calculate_combinations(dead_load, live_load)
            
            worksheet.write(row_num, 0, str(floor.level_number), cell_format)
            worksheet.write(row_num, 1, room.name, cell_format)
            worksheet.write(row_num, 2, room.area_m2, cell_format)
            worksheet.write(row_num, 3, room.confirmed_occupancy or "Unconfirmed", cell_format)
            worksheet.write(row_num, 4, dead_load, cell_format)
            worksheet.write(row_num, 5, live_load, cell_format)
            worksheet.write(row_num, 6, combos["governing_uls"], cell_format)
            worksheet.write(row_num, 7, combos["governing_sls"], cell_format)
            
            row_num += 1
            
    workbook.close()
    return file_path

def generate_pdf(project: Project, db: Session) -> str:
    exports_dir = "exports"
    os.makedirs(exports_dir, exist_ok=True)
    file_path = os.path.join(exports_dir, f"Project_{project.id}_Calculation_Report.pdf")
    
    from services.pdf_report import build_calculation_report
    build_calculation_report(project, db, file_path)
    
    return file_path
