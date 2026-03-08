"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

interface Room {
  id: number;
  floor_id: number;
  name: string;
  area_m2: number;
  inferred_occupancy: string | null;
  inference_confidence: number | null;
  confirmed_occupancy: string | null;
  live_load_kN_m2: number | null;
}

const OCCUPANCIES = [
  "office", "residential", "corridor", "car_park",
  "roof_terrace", "plant_room", "storage"
];

export default function RoomConfirmationTable({ projectId }: { projectId: string }) {
  const router = useRouter();
  const [rooms, setRooms] = useState<Room[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRooms();
  }, [projectId]);

  const fetchRooms = async () => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/projects/${projectId}/rooms`);
      if (res.ok) {
        setRooms(await res.json());
      }
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  const handleConfirm = async (roomId: number, occupancy: string) => {
    if (!occupancy) return;
    try {
      const res = await fetch(`http://127.0.0.1:8000/projects/${projectId}/rooms/${roomId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirmed_occupancy: occupancy })
      });
      if (res.ok) {
        const updatedRoom = await res.json();
        setRooms(rooms.map(r => r.id === roomId ? updatedRoom : r));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const allConfirmed = rooms.length > 0 && rooms.every(r => r.confirmed_occupancy !== null);

  if (loading) return <div className="text-center p-12 animate-pulse">Loading rooms...</div>;

  return (
    <div className="space-y-6 animate-in slide-in-from-bottom-4 duration-500">
      <Card className="glass shadow-xl border-primary/20">
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle className="text-2xl">Room Occupancy Review</CardTitle>
              <CardDescription>Confirm or override inferred occupancies to assign live loads.</CardDescription>
            </div>
            <Button
              onClick={() => router.push(`/projects/${projectId}/buildup`)}
              disabled={!allConfirmed}
              className={`rounded-full transition-all duration-300 ${allConfirmed ? 'ring-2 ring-primary ring-offset-2' : ''}`}
            >
              Next: Floor Buildup
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="rounded-md border bg-white overflow-hidden shadow-sm">
            <Table>
              <TableHeader className="bg-muted/50">
                <TableRow>
                  <TableHead>Floor ID</TableHead>
                  <TableHead>Room Name (IFC)</TableHead>
                  <TableHead>Area (m²)</TableHead>
                  <TableHead>Inferred</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Confirmed Occupancy</TableHead>
                  <TableHead className="text-right">Live Load</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rooms.map(r => {
                  const conf = r.inference_confidence || 0;
                  let badgeVariant = "destructive";
                  let confLabel = "Poor (<50%)";
                  if (conf >= 0.8) {
                    badgeVariant = "default"; // green-ish in custom CSS ideally, but we'll use default
                    confLabel = "High (≥80%)";
                  } else if (conf >= 0.5) {
                    badgeVariant = "secondary";
                    confLabel = "Medium (50-79%)";
                  }

                  return (
                    <TableRow key={r.id} className="group hover:bg-muted/30 transition-colors">
                      <TableCell className="font-medium">{r.floor_id}</TableCell>
                      <TableCell>{r.name}</TableCell>
                      <TableCell>{r.area_m2.toFixed(1)}</TableCell>
                      <TableCell className="capitalize">{r.inferred_occupancy || "None"}</TableCell>
                      <TableCell>
                        <Badge variant={badgeVariant as any} className={conf >= 0.8 ? 'bg-green-500 hover:bg-green-600 font-bold' : conf >= 0.5 ? 'bg-amber-500 hover:bg-amber-600' : ''}>
                          {Math.round(conf * 100)}%
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <select
                          className={`flex h-9 w-full rounded-md border px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-primary ${r.confirmed_occupancy ? 'border-green-500 bg-green-50' : 'border-destructive bg-destructive/10'}`}
                          value={r.confirmed_occupancy || ""}
                          onChange={(e) => handleConfirm(r.id, e.target.value)}
                        >
                          <option value="" disabled>Select Occupancy</option>
                          {OCCUPANCIES.map(occ => (
                            <option key={occ} value={occ}>{occ.replace("_", " ")}</option>
                          ))}
                        </select>
                      </TableCell>
                      <TableCell className="text-right font-semibold text-primary">
                        {r.live_load_kN_m2 ? `${r.live_load_kN_m2.toFixed(2)} kN/m²` : "-"}
                      </TableCell>
                    </TableRow>
                  );
                })}
                {rooms.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={7} className="text-center h-24 text-muted-foreground">
                      No rooms found. Did the IFC parse correctly?
                    </TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
