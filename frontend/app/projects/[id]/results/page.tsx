"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

interface LoadResult {
  room_id: number;
  floor_level: number;
  room_name: string;
  area_m2: number;
  dead_load_kN_m2: number;
  live_load_kN_m2: number;
  uls_governing: number;
  sls_governing: number;
}

export default function ResultsPage({ params }: { params: { id: string } }) {
  const projectId = params.id;
  const [results, setResults] = useState<LoadResult[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/projects/${projectId}/load-schedule`)
      .then(r => r.json())
      .then(data => {
        if (Array.isArray(data)) setResults(data);
        setLoading(false);
      })
      .catch(e => {
        console.error(e);
        setLoading(false);
      });
  }, [projectId]);

  const handleExport = async (type: 'excel' | 'pdf') => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/projects/${projectId}/export/${type}`, {
        method: "POST"
      });
      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `Project_${projectId}_Load_Schedule.${type === 'excel' ? 'xlsx' : 'pdf'}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
      } else {
        alert(`Export to ${type.toUpperCase()} failed.`);
      }
    } catch (e) {
      console.error(e);
      alert(`Export to ${type.toUpperCase()} failed.`);
    }
  };

  if (loading) return <div className="text-center p-12 animate-pulse">Loading calculation results...</div>;

  const floors = Array.from(new Set(results.map(r => r.floor_level))).sort();

  return (
    <div className="max-w-6xl mx-auto space-y-8 animate-in slide-in-from-bottom-4 duration-500 py-8">
      <div className="flex justify-between items-center bg-white/50 backdrop-blur-md p-6 rounded-2xl shadow-lg border border-white/20">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-blue-700 to-indigo-700">Calculation Results</h1>
          <p className="text-muted-foreground">Review structural load takeoffs per ASCE 7-22 and download engineering reports.</p>
        </div>
        <div className="flex space-x-4">
          <Button onClick={() => handleExport('excel')} className="bg-emerald-600 hover:bg-emerald-700 text-white shadow-lg rounded-full">
            Export Excel
          </Button>
          <Button onClick={() => handleExport('pdf')} className="bg-rose-600 hover:bg-rose-700 text-white shadow-lg rounded-full">
            Export PDF
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {floors.map(floorLvl => {
          const floorRooms = results.filter(r => r.floor_level === floorLvl);
          const dead = floorRooms.length > 0 ? floorRooms[0].dead_load_kN_m2 : 0;
          const maxLive = Math.max(...floorRooms.map(r => r.live_load_kN_m2));
          return (
            <Card key={floorLvl} className="glass border-t-4 border-t-indigo-500 hover:shadow-2xl transition-all hover:-translate-y-1">
              <CardHeader>
                <CardTitle>Level {floorLvl} Summary</CardTitle>
                <CardDescription>Uniform Dead Load & Governing Live Load</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex justify-between items-center p-3 bg-muted/50 rounded-lg">
                  <span className="font-medium text-muted-foreground">Dead Load (D)</span>
                  <span className="text-xl font-bold text-indigo-700">{dead.toFixed(2)} kN/m²</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-muted/50 rounded-lg">
                  <span className="font-medium text-muted-foreground">Max Live Load (L)</span>
                  <span className="text-xl font-bold text-blue-700">{maxLive.toFixed(2)} kN/m²</span>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <Card className="glass shadow-xl">
        <CardHeader>
          <CardTitle>Detailed Load Schedule</CardTitle>
          <CardDescription>Zone-by-zone limit state results (ULS & SLS)</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="rounded-md border bg-white overflow-hidden shadow-sm">
            <Table>
              <TableHeader className="bg-muted/30">
                <TableRow>
                  <TableHead>Level</TableHead>
                  <TableHead>Room</TableHead>
                  <TableHead>Area (m²)</TableHead>
                  <TableHead>Dead (kN/m²)</TableHead>
                  <TableHead>Live (kN/m²)</TableHead>
                  <TableHead className="font-bold text-indigo-700">ULS (kN/m²)</TableHead>
                  <TableHead className="font-bold text-blue-700 text-right">SLS (kN/m²)</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {results.map((r, i) => (
                  <TableRow key={i} className="hover:bg-muted/20 transition-colors group">
                    <TableCell className="font-medium">L{r.floor_level}</TableCell>
                    <TableCell>{r.room_name}</TableCell>
                    <TableCell>{r.area_m2.toFixed(1)}</TableCell>
                    <TableCell>{r.dead_load_kN_m2.toFixed(2)}</TableCell>
                    <TableCell>{r.live_load_kN_m2.toFixed(2)}</TableCell>
                    <TableCell className="font-bold text-indigo-700 bg-indigo-50/30 group-hover:bg-indigo-50/50 transition-colors">
                      {r.uls_governing.toFixed(2)}
                    </TableCell>
                    <TableCell className="text-right font-bold text-blue-700 bg-blue-50/30 group-hover:bg-blue-50/50 transition-colors">
                      {r.sls_governing.toFixed(2)}
                    </TableCell>
                  </TableRow>
                ))}
                {results.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={7} className="text-center h-24 text-muted-foreground">
                      No results found. Did you complete the calculation step?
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
