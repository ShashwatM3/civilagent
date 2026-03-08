"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function NewProjectPage() {
  const router = useRouter();
  const [projectId, setProjectId] = useState<number | null>(null);

  // Section 1 State
  const [name, setName] = useState("");
  const [city, setCity] = useState("");
  const [heightStr, setHeightStr] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Section 2 State
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      const config = { city, building_height_m: heightStr ? parseFloat(heightStr) : null };
      const res = await fetch("http://127.0.0.1:8000/projects/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, config })
      });
      if (res.ok) {
        const data = await res.json();
        setProjectId(data.id);
      }
    } catch (err) {
      console.error(err);
    }
    setIsSubmitting(false);
  };

  const handleUploadIFC = async () => {
    if (!file || !projectId) return;
    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(`http://127.0.0.1:8000/projects/${projectId}/upload-ifc`, {
        method: "POST",
        body: formData
      });

      if (res.ok) {
        router.push(`/projects/${projectId}/rooms`);
        return;
      } else {
        const errText = await res.text();
        console.error("Upload failed", errText);
        alert(`Upload failed: ${errText}`);
      }
    } catch (err: any) {
      console.error(err);
      alert(`An error occurred: ${err.message || 'Unknown error'}`);
    }
    setIsUploading(false);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight mb-2 text-transparent bg-clip-text bg-gradient-to-r from-blue-700 to-indigo-700">Create New Project</h1>
        <p className="text-muted-foreground">Define project parameters and upload your IFC model.</p>
      </div>

      <Card className={`glass transition-all duration-500 ${projectId ? 'opacity-60 grayscale scale-[0.98]' : 'scale-100 shadow-xl'}`}>
        <CardHeader>
          <CardTitle>1. Project Details</CardTitle>
          <CardDescription>Enter the basic properties for the structural calculation.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCreateProject} className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-semibold">Project Name</label>
              <input required value={name} onChange={e => setName(e.target.value)} disabled={!!projectId} className="flex h-10 w-full rounded-md border border-input bg-white px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50" placeholder="e.g. Skyline Tower" />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-semibold">City</label>
              <input required value={city} onChange={e => setCity(e.target.value)} disabled={!!projectId} className="flex h-10 w-full rounded-md border border-input bg-white px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50" placeholder="e.g. New York" />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-semibold">Building Height (m) <span className="text-muted-foreground font-normal">- Optional</span></label>
              <input type="number" step="0.1" value={heightStr} onChange={e => setHeightStr(e.target.value)} disabled={!!projectId} className="flex h-10 w-full rounded-md border border-input bg-white px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50" placeholder="Derived from IFC if blank" />
            </div>
            {!projectId && (
              <Button type="submit" disabled={isSubmitting} className="w-full h-12 text-lg rounded-full">
                {isSubmitting ? "Saving..." : "Save Project & Continue"}
              </Button>
            )}
          </form>
        </CardContent>
      </Card>

      {projectId && (
        <Card className="glass animate-in fade-in slide-in-from-bottom-8 duration-700 border-primary shadow-2xl border-2">
          <CardHeader>
            <CardTitle>2. Upload IFC Model</CardTitle>
            <CardDescription>Upload your .ifc file. The system will automatically parse storeys and rooms.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className={`border-2 border-dashed ${file ? 'border-primary bg-primary/10' : 'border-primary/50 bg-primary/5'} rounded-xl p-16 text-center hover:bg-primary/10 transition-colors cursor-pointer relative overflow-hidden group`}>
              <input
                type="file"
                accept=".ifc"
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
              <div className="pointer-events-none transform transition-transform group-hover:scale-105">
                {file ? (
                  <div className="flex flex-col items-center">
                    <div className="w-16 h-16 bg-primary/20 rounded-full flex items-center justify-center mb-4">
                      <span className="text-2xl text-primary font-bold">✓</span>
                    </div>
                    <p className="text-xl font-bold text-primary">{file.name}</p>
                    <p className="text-sm text-primary/70 mt-1">Ready to parse</p>
                  </div>
                ) : (
                  <>
                    <div className="w-16 h-16 bg-primary/10 text-primary rounded-full flex items-center justify-center mb-4 mx-auto">
                      <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><polyline points="17 8 12 3 7 8" /><line x1="12" x2="12" y1="3" y2="15" /></svg>
                    </div>
                    <p className="text-lg font-bold mb-1">Click to browse or drag and drop</p>
                    <p className="text-sm text-muted-foreground">Only .ifc files are supported</p>
                  </>
                )}
              </div>
            </div>

            <Button
              onClick={handleUploadIFC}
              disabled={!file || isUploading}
              className="w-full h-12 text-lg rounded-full"
            >
              {isUploading ? "Uploading & Parsing (This may take a minute)..." : "Upload & Parse"}
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
