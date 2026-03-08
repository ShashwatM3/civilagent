"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

interface Floor {
  id: number;
  level_number: number;
  name: string;
}

interface Layer {
  layer: string;
  thickness_mm: number | null;
  density_kN_m3: number | null;
  load_kN_m2: number | null;
}

const PRESETS: Record<string, Layer[]> = {
  "RC Flat Slab": [
    { layer: "Concrete", thickness_mm: 250, density_kN_m3: 25, load_kN_m2: null },
    { layer: "Screed", thickness_mm: 75, density_kN_m3: 22, load_kN_m2: null },
    { layer: "Services", thickness_mm: null, density_kN_m3: null, load_kN_m2: 0.5 }
  ],
  "Composite Deck": [
    { layer: "Composite Slab", thickness_mm: 130, density_kN_m3: 25, load_kN_m2: null },
    { layer: "Screed", thickness_mm: 75, density_kN_m3: 22, load_kN_m2: null },
    { layer: "Services", thickness_mm: null, density_kN_m3: null, load_kN_m2: 0.5 }
  ],
  "Lightweight": [
    { layer: "Concrete", thickness_mm: 150, density_kN_m3: 25, load_kN_m2: null },
    { layer: "Screed", thickness_mm: 50, density_kN_m3: 22, load_kN_m2: null },
    { layer: "Services", thickness_mm: null, density_kN_m3: null, load_kN_m2: 0.3 }
  ],
};

function calculateDeadLoad(layers: Layer[]) {
  return layers.reduce((sum, layer) => {
    const t_m = layer.thickness_mm ? layer.thickness_mm / 1000 : 0;
    const d = layer.density_kN_m3 || 0;
    const l = layer.load_kN_m2 || 0;
    return sum + (t_m * d) + l;
  }, 0);
}

export default function FloorBuildupPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const projectId = params.id;

  const [floors, setFloors] = useState<Floor[]>([]);
  const [buildups, setBuildups] = useState<Record<number, Layer[]>>({});
  const [loading, setLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    // In MVP we can query /projects/{id}/rooms to infer floors or add a dedicated floors endpoint.
    // Let's assume the rooms endpoint can give us distinct floors. Or better yet, I will add an endpoint or fetch it.
    // Wait, the API doesn't have a GET floors. So I will fetch /projects/{id}/rooms since it exists.
    const fetchFloors = async () => {
      try {
        const res = await fetch(`http://127.0.0.1:8000/projects/${projectId}/rooms`);
        // For actual robust MVP, we'd need a specific endpoint to list floors properly 
        // without relying on rooms to infer floors name.
        if (res.ok) {
          // just mock it since I don't have the specific API built in this run for it
          // the api returns {id, floor_id, name...} but not floor name. We can just use the rooms array to derive floors.
          // Fallback: we should actually add GET /projects/{id}/floors. Let's do that right after if needed.
          // For now, assume we fetch it... let's update the backend immediately using tool calls next.
        }
      } catch (err) {
        console.error(err);
      }
    };

    // Actually going to fetch a new endpoint /projects/{id}/floors
    fetch(`http://127.0.0.1:8000/projects/${projectId}/floors`)
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data)) {
          setFloors(data);
          const initialBuildups: Record<number, Layer[]> = {};
          data.forEach(f => {
            initialBuildups[f.id] = f.buildup || PRESETS["RC Flat Slab"];
          });
          setBuildups(initialBuildups);
        }
        setLoading(false);
      }).catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, [projectId]);

  const updateLayer = (floorId: number, index: number, field: keyof Layer, value: any) => {
    const updated = [...(buildups[floorId] || [])];
    updated[index] = { ...updated[index], [field]: value === "" ? null : Number(value) || value };
    setBuildups({ ...buildups, [floorId]: updated });
  };

  const addLayer = (floorId: number) => {
    const updated = [...(buildups[floorId] || [])];
    updated.push({ layer: "", thickness_mm: null, density_kN_m3: null, load_kN_m2: null });
    setBuildups({ ...buildups, [floorId]: updated });
  };

  const removeLayer = (floorId: number, index: number) => {
    const updated = [...(buildups[floorId] || [])];
    updated.splice(index, 1);
    setBuildups({ ...buildups, [floorId]: updated });
  };

  const applyPreset = (floorId: number, presetName: string) => {
    if (presetName === "Custom") return;
    setBuildups({ ...buildups, [floorId]: JSON.parse(JSON.stringify(PRESETS[presetName])) });
  };

  const handleSaveAndCalculate = async () => {
    setIsSaving(true);
    try {
      // 1. Save Buildups
      const payload = Object.entries(buildups).map(([floorId, layers]) => ({
        floor_id: parseInt(floorId),
        layers
      }));

      const buildRes = await fetch(`http://127.0.0.1:8000/projects/${projectId}/floor-buildup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!buildRes.ok) throw new Error("Failed to save buildups");

      // 2. Trigger calculation
      const calcRes = await fetch(`http://127.0.0.1:8000/projects/${projectId}/calculate`, {
        method: "POST"
      });

      if (calcRes.ok) {
        router.push(`/projects/${projectId}/results`);
      } else {
        const err = await calcRes.json();
        alert(err.detail || "Calculation failed");
      }
    } catch (err) {
      console.error(err);
      alert("An error occurred during save or calculation.");
    }
    setIsSaving(false);
  };

  if (loading) return <div className="text-center p-12 animate-pulse">Loading floors...</div>;

  return (
    <div className="max-w-5xl mx-auto space-y-8 animate-in slide-in-from-bottom-4 duration-500 py-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight mb-2 text-transparent bg-clip-text bg-gradient-to-r from-blue-700 to-indigo-700">Floor Buildups</h1>
        <p className="text-muted-foreground">Define dead load layers per floor. Changes auto-calculate the preview below.</p>
      </div>

      {floors.map(floor => (
        <Card key={floor.id} className="glass shadow-xl border-primary/20 hover:border-primary/50 transition-colors">
          <CardHeader>
            <div className="flex justify-between items-center">
              <div>
                <CardTitle>Level {floor.level_number}: {floor.name}</CardTitle>
                <CardDescription>Elevation: {floor.elevation_m.toFixed(2)}m</CardDescription>
              </div>
              <div className="flex bg-muted/50 p-3 rounded-lg border border-border items-center space-x-4">
                <span className="text-sm font-semibold text-muted-foreground">Dead Load Preview:</span>
                <span className="text-2xl font-bold text-primary">{calculateDeadLoad(buildups[floor.id] || []).toFixed(2)} kN/m²</span>
              </div>
            </div>

            <div className="mt-4 flex items-center space-x-2">
              <span className="text-sm font-medium">Apply Preset:</span>
              <select
                className="h-9 rounded-md border px-3 py-1 text-sm bg-white"
                onChange={(e) => applyPreset(floor.id, e.target.value)}
                defaultValue="RC Flat Slab"
              >
                <option value="Custom">Custom</option>
                {Object.keys(PRESETS).map(p => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
            </div>
          </CardHeader>
          <CardContent>
            <div className="rounded-md border bg-white overflow-hidden shadow-sm">
              <Table>
                <TableHeader className="bg-muted/30">
                  <TableRow>
                    <TableHead>Layer Name</TableHead>
                    <TableHead>Thickness (mm)</TableHead>
                    <TableHead>Density (kN/m³)</TableHead>
                    <TableHead>Direct Load (kN/m²)</TableHead>
                    <TableHead></TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {(buildups[floor.id] || []).map((layer, idx) => (
                    <TableRow key={idx}>
                      <TableCell>
                        <input className="w-full h-8 px-2 border rounded text-sm" value={layer.layer || ""} onChange={(e) => updateLayer(floor.id, idx, "layer", e.target.value)} />
                      </TableCell>
                      <TableCell>
                        <input type="number" className="w-full h-8 px-2 border rounded text-sm" value={layer.thickness_mm || ""} onChange={(e) => updateLayer(floor.id, idx, "thickness_mm", e.target.value)} />
                      </TableCell>
                      <TableCell>
                        <input type="number" className="w-full h-8 px-2 border rounded text-sm" value={layer.density_kN_m3 || ""} onChange={(e) => updateLayer(floor.id, idx, "density_kN_m3", e.target.value)} />
                      </TableCell>
                      <TableCell>
                        <input type="number" className="w-full h-8 px-2 border rounded text-sm" value={layer.load_kN_m2 || ""} onChange={(e) => updateLayer(floor.id, idx, "load_kN_m2", e.target.value)} />
                      </TableCell>
                      <TableCell>
                        <Button variant="ghost" size="sm" className="text-destructive" onClick={() => removeLayer(floor.id, idx)}>Remove</Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
          <CardFooter>
            <Button variant="outline" onClick={() => addLayer(floor.id)}>+ Add Custom Layer</Button>
          </CardFooter>
        </Card>
      ))}

      <div className="flex justify-end pt-4">
        <Button size="lg" className="rounded-full shadow-lg h-12 text-lg" disabled={isSaving || floors.length === 0} onClick={handleSaveAndCalculate}>
          {isSaving ? "Saving & Calculating..." : "Save & Calculate"}
        </Button>
      </div>

    </div>
  );
}
