import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface Project {
  id: number;
  name: string;
  created_at: string;
  status: string;
}

// Ensure the page doesn't cache projects statically
export const dynamic = 'force-dynamic';

async function getProjects(): Promise<Project[]> {
  try {
    const res = await fetch("http://127.0.0.1:8000/projects/", { cache: "no-store" });
    if (!res.ok) return [];
    return res.json();
  } catch (e) {
    return [];
  }
}

export default async function Dashboard() {
  const projects = await getProjects();

  return (
    <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-extrabold tracking-tight lg:text-5xl mb-2 text-transparent bg-clip-text bg-gradient-to-r from-blue-700 to-indigo-700">
            Projects
          </h1>
          <p className="text-lg text-muted-foreground">Manage your structural load takeoff projects.</p>
        </div>
        <Link href="/projects/new">
          <Button size="lg" className="rounded-full shadow-lg hover:shadow-xl transition-all">
            + New Project
          </Button>
        </Link>
      </div>

      {projects.length === 0 ? (
        <Card className="glass flex flex-col items-center justify-center p-16 text-center border-dashed border-2">
          <CardHeader>
            <CardTitle className="text-2xl">No projects yet</CardTitle>
            <CardDescription className="text-md">Create your first project to get started</CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/projects/new">
              <Button size="lg" variant="default" className="rounded-full">Create Project</Button>
            </Link>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((p) => (
            <Card key={p.id} className="glass hover:shadow-2xl transition-all duration-300 hover:-translate-y-2 border-t-4 border-t-primary">
              <CardHeader>
                <div className="flex justify-between items-start mb-2">
                  <CardTitle className="text-xl">{p.name}</CardTitle>
                  <Badge variant={p.status === "calculated" ? "default" : "secondary"} className="capitalize">
                    {p.status}
                  </Badge>
                </div>
                <CardDescription>
                  Created on {new Date(p.created_at).toLocaleDateString()}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Link href={`/projects/${p.id}/rooms`}>
                  <Button variant="secondary" className="w-full relative overflow-hidden group">
                    <span className="relative z-10">Open Project</span>
                    <div className="absolute inset-0 bg-primary/10 transform scale-x-0 group-hover:scale-x-100 transition-transform origin-left rounded-md"></div>
                  </Button>
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
