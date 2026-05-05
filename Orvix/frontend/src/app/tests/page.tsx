"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "@/components/DashboardLayout";
import { roadmapService } from "@/services/roadmap.service";
import { FileCode2, Loader2, ChevronRight, Clock, Trophy, Lock, CheckCircle, AlertCircle } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";

interface PhaseInfo {
  id: number;
  name: string;
  order: number;
  status: string;
  difficulty: string;
  topics: string[];
  best_score?: number | null;
  estimated_days?: number;
}

export default function TestsPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [phases, setPhases] = useState<PhaseInfo[]>([]);
  const [hasRoadmap, setHasRoadmap] = useState(false);

  useEffect(() => {
    roadmapService.getActive()
      .then((res) => {
        if (res && res.phases) {
          setHasRoadmap(true);
          setPhases(res.phases);
        } else {
          setHasRoadmap(false);
        }
      })
      .catch(() => {
        setHasRoadmap(false);
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto space-y-8 animate-in fade-in duration-500 pb-12">
        
        <header>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
            Tests & Challenges
          </h1>
          <p className="text-slate-400 mt-2">
            Validate your knowledge through AI-generated assessments for each phase.
          </p>
        </header>

        {loading ? (
          <div className="flex items-center justify-center min-h-[50vh]">
            <Loader2 className="w-12 h-12 text-blue-500 animate-spin" />
          </div>
        ) : !hasRoadmap ? (
          <div className="glass-panel p-12 md:p-20 flex flex-col items-center text-center border border-slate-800 rounded-3xl bg-slate-900/50 shadow-2xl">
            <div className="h-24 w-24 bg-purple-500/10 rounded-full flex items-center justify-center mb-6">
               <FileCode2 className="w-12 h-12 text-purple-400" />
            </div>
            <h2 className="text-2xl font-bold text-white mb-4">
               No Active Curriculum
            </h2>
            <p className="text-slate-400 text-lg max-w-lg mb-8 leading-relaxed">
               Generate your AI roadmap first. Practical evaluations and coding assessments are directly linked to your curriculum phases.
            </p>
            <Link 
               href="/roadmap/generate" 
               className="group px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl transition-all shadow-[0_0_20px_rgba(37,99,235,0.3)] hover:shadow-[0_0_30px_rgba(37,99,235,0.5)] flex items-center gap-2"
            >
               Build Curriculum Now <FileCode2 className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </Link>
          </div>
        ) : (
          <div className="space-y-4">
            {phases.map((phase, index) => {
              const isLocked = phase.status === "locked";
              const isCompleted = phase.status === "completed";
              const hasScore = phase.best_score !== null && phase.best_score !== undefined;
              const passed = hasScore && (phase.best_score ?? 0) >= 70;
              
              return (
                <div
                  key={phase.id}
                  className={`glass-panel p-6 border rounded-xl transition-all ${
                    isLocked
                      ? "border-slate-800 opacity-60"
                      : isCompleted
                      ? "border-emerald-500/20 hover:border-emerald-500/40 cursor-pointer"
                      : "border-blue-500/20 hover:border-blue-500/40 cursor-pointer"
                  }`}
                  onClick={() => !isLocked && router.push(`/phase/${phase.id}/test`)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      
                      {/* Phase number badge */}
                      <div className={`w-12 h-12 rounded-xl flex items-center justify-center font-bold text-lg border-2 ${
                        isCompleted ? "bg-emerald-500/10 border-emerald-500/50 text-emerald-400" :
                        isLocked ? "bg-slate-900 border-slate-800 text-slate-600" :
                        "bg-blue-500/10 border-blue-500/50 text-blue-400"
                      }`}>
                        {isLocked ? <Lock className="w-5 h-5" /> : index + 1}
                      </div>

                      <div>
                        <h3 className="text-lg font-bold text-white">{phase.name}</h3>
                        <div className="flex items-center gap-3 mt-1">
                          <span className="text-xs font-semibold px-2 py-0.5 rounded bg-slate-800 text-slate-400">
                            {phase.difficulty}
                          </span>
                          {phase.estimated_days && (
                            <span className="text-xs text-slate-500 flex items-center gap-1">
                              <Clock className="w-3 h-3" /> {phase.estimated_days} days
                            </span>
                          )}
                          <span className="text-xs text-slate-500">
                            {phase.topics?.slice(0, 3).join(", ")}{phase.topics?.length > 3 ? ` +${phase.topics.length - 3}` : ""}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-4">
                      {hasScore && (
                        <div className="text-right">
                          <div className={`text-xl font-black ${passed ? 'text-emerald-400' : 'text-amber-400'}`}>
                            {phase.best_score}%
                          </div>
                          <div className="text-xs text-slate-500">Best Score</div>
                        </div>
                      )}

                      <div className="flex items-center gap-2">
                        {isCompleted && <CheckCircle className="w-5 h-5 text-emerald-400" />}
                        {isLocked ? (
                          <span className="text-xs text-slate-600 font-medium">Locked</span>
                        ) : (
                          <ChevronRight className="w-5 h-5 text-slate-500" />
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Score indicator bar */}
                  {hasScore && (
                    <div className="mt-4 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                      <div 
                        className={`h-full rounded-full transition-all ${passed ? 'bg-emerald-500' : 'bg-amber-500'}`} 
                        style={{ width: `${Math.min(100, phase.best_score ?? 0)}%` }} 
                      />
                    </div>
                  )}
                </div>
              );
            })}

            {/* Legend */}
            <div className="flex items-center justify-center gap-6 pt-4 text-xs text-slate-500">
              <span className="flex items-center gap-1.5"><div className="w-2 h-2 rounded-full bg-blue-500" /> Available</span>
              <span className="flex items-center gap-1.5"><CheckCircle className="w-3 h-3 text-emerald-400" /> Completed</span>
              <span className="flex items-center gap-1.5"><Lock className="w-3 h-3 text-slate-600" /> Locked</span>
              <span className="flex items-center gap-1.5"><AlertCircle className="w-3 h-3 text-amber-400" /> Score &lt;70% = retry</span>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
