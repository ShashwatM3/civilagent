import ifcopenshell
from sqlalchemy.orm import Session
from models import Project, Floor, Room
from calculations.code_tables import OCCUPANCY_KEYWORDS
from rapidfuzz import fuzz, process

def get_inferred_occupancy(room_name: str) -> tuple[str, float]:
    if not room_name:
        return None, 0.0
        
    best_category = None
    best_score = 0.0
    
    for category, keywords in OCCUPANCY_KEYWORDS.items():
        res = process.extractOne(room_name.lower(), keywords, scorer=fuzz.partial_ratio)
        if res:
            score = res[1]
            if score > best_score:
                best_score = score
                best_category = category
                
    return best_category, best_score / 100.0

def parse_ifc(file_path: str, project: Project, db: Session):
    model = ifcopenshell.open(file_path)
    storeys = model.by_type("IfcBuildingStorey")
    spaces = model.by_type("IfcSpace")
    
    floor_map = {}
    elevations = []
    
    for s in storeys:
        elev = float(s.Elevation) if s.Elevation is not None else 0.0
        elevations.append(elev)
        
        floor = Floor(
            project_id=project.id,
            level_number=int(s.id()),
            name=s.Name or s.LongName or "Unnamed Floor",
            elevation_m=elev
        )
        db.add(floor)
        db.flush()
        floor_map[s.GlobalId] = floor
        
    if elevations:
        h = max(elevations) - min(elevations)
        if hasattr(project, "config") and isinstance(project.config, dict):
            if "building_height_m" not in project.config or project.config["building_height_m"] is None:
                new_cfg = dict(project.config)
                new_cfg["building_height_m"] = round(h, 2)
                project.config = new_cfg
        elif not project.config:
            project.config = {"building_height_m": round(h, 2)}
            
    for sp in spaces:
        floor_guid = None
        for rel in model.get_inverse(sp):
            if rel.is_a("IfcRelContainedInSpatialStructure"):
                if rel.RelatingStructure.is_a("IfcBuildingStorey"):
                    floor_guid = rel.RelatingStructure.GlobalId
                    break
        
        floor = floor_map.get(floor_guid) if floor_guid else (list(floor_map.values())[0] if floor_map else None)
        if not floor:
            continue
            
        name = sp.Name or ""
        long_name = sp.LongName or ""
        search_name = f"{name} {long_name}".strip()
        
        area = 0.0
        for rel in model.get_inverse(sp):
            if rel.is_a("IfcRelDefinesByProperties"):
                prop_set = rel.RelatingPropertyDefinition
                if prop_set.is_a("IfcElementQuantity"):
                    for q in prop_set.Quantities:
                        if q.is_a("IfcQuantityArea") and q.Name == "NetFloorArea":
                            area = q.AreaValue
        if area == 0.0:
            area = 10.0 # MVP fallback
            
        occ, conf = get_inferred_occupancy(search_name)
        
        # Default all rooms to "office" for testing purposes as requested by user
        confirmed_occ = "office"
        occ = "office"
        conf = 1.0
        
        room = Room(
            floor_id=floor.id,
            ifc_guid=sp.GlobalId,
            name=search_name or "Unnamed Room",
            area_m2=area,
            inferred_occupancy=occ,
            inference_confidence=conf,
            confirmed_occupancy=confirmed_occ
        )
        if confirmed_occ:
            from calculations.live_load import get_live_load
            room.live_load_kN_m2 = get_live_load(confirmed_occ)
        db.add(room)
        
    db.commit()
