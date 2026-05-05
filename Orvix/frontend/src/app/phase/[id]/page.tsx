"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import DashboardLayout from "@/components/DashboardLayout";
import { api } from "@/lib/api";
import { Loader2, ArrowLeft, PlayCircle, BookOpen, Clock, Lock, CheckCircle, Trophy, BarChart3 } from "lucide-react";
import Link from "next/link";
import toast from "react-hot-toast";
import { Phase } from "@/services/roadmap.service";

interface PhaseDetail extends Phase {
  roadmap_id?: number;
  career_goal?: string;
}

export default function PhaseDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  
  const [phase, setPhase] = useState<PhaseDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get(`/api/v1/phase/${id}`)
      .then(res => {
         setPhase(res.data);
      })
      .catch(e => {
         toast.error("Failed to load Phase data.");
         router.push("/dashboard");
      })
      .finally(() => setLoading(false));
  }, [id, router]);

  if (loading) {
     return (
       <DashboardLayout>
         <div className="flex h-64 items-center justify-center">
            <Loader2 className="w-10 h-10 animate-spin text-blue-500" />
         </div>
       </DashboardLayout>
     );
  }

  if (!phase) return null;

  const isCompleted = phase.status === "completed";
  const isLocked = phase.status === "locked";

  return (
    <DashboardLayout>
       <div className="max-w-4xl mx-auto space-y-8 animate-in fade-in duration-500 pb-12">
          
          <button onClick={() => router.push("/dashboard")} className="flex items-center text-sm font-medium text-slate-400 hover:text-white transition-colors">
            <ArrowLeft className="w-4 h-4 mr-2" /> Back to Dashboard
          </button>

          <header className="glass-panel p-8 relative overflow-hidden border border-blue-500/20">
             <div className="absolute -top-24 -right-24 w-48 h-48 bg-blue-500/10 rounded-full blur-3xl pointer-events-none" />
             
             <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
                <div>
                   <div className="flex items-center gap-3 mb-3">
                      <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-slate-800 text-blue-400 border border-blue-500/20">
                        {phase.difficulty || "Adaptive"}
                      </span>
                      {isCompleted && (
                         <span className="flex items-center gap-1 text-emerald-400 text-sm font-bold">
                            <CheckCircle className="w-4 h-4" /> Mastered
                         </span>
                      )}
                      {isLocked && (
                         <span className="flex items-center gap-1 text-slate-500 text-sm font-bold">
                            <Lock className="w-4 h-4" /> Requirements Pending
                         </span>
                      )}
                   </div>
                   <h1 className="text-4xl font-extrabold text-white tracking-tight mb-2">{phase.name}</h1>
                   <p className="text-slate-400 text-lg max-w-xl">Deep dive into {phase.name.toLowerCase()} topics customized for your knowledge scope.</p>
                </div>

                <div className="flex gap-6">
                   <div className="flex flex-col items-end">
                      <span className="text-slate-500 text-sm font-semibold flex items-center gap-1">
                         <Clock className="w-4 h-4" /> Estimated Time
                      </span>
                      <span className="text-white font-bold text-xl">{phase.estimated_days ?? "—"} days</span>
                   </div>
                   {phase.best_score !== null && phase.best_score !== undefined && (
                      <div className="flex flex-col items-end">
                         <span className="text-slate-500 text-sm font-semibold flex items-center gap-1">
                            <Trophy className="w-4 h-4" /> Best Score
                         </span>
                         <span className={`font-bold text-xl ${phase.best_score >= 75 ? 'text-emerald-400' : 'text-amber-400'}`}>{phase.best_score}%</span>
                      </div>
                   )}
                   {phase.attempts !== undefined && phase.attempts > 0 && (
                      <div className="flex flex-col items-end">
                         <span className="text-slate-500 text-sm font-semibold flex items-center gap-1">
                            <BarChart3 className="w-4 h-4" /> Attempts
                         </span>
                         <span className="text-white font-bold text-xl">{phase.attempts}/3</span>
                      </div>
                   )}
                </div>
             </div>
          </header>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
             <div className="md:col-span-2 space-y-6">
                <section className="glass-panel p-8 border border-slate-800">
                   <h3 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
                     <BookOpen className="text-blue-400 w-5 h-5" /> Core Topics Covered
                   </h3>
                   <ul className="space-y-4">
                      {phase.topics?.map((topic: string, i: number) => (
                         <li key={i} className="flex items-start gap-4">
                            <div className="mt-1 w-2 h-2 rounded-full bg-blue-500 shadow-[0_0_8px_rgba(59,130,246,0.8)]" />
                            <span className="text-slate-300 font-medium">{topic}</span>
                         </li>
                      ))}
                   </ul>
                </section>

                {phase.skills && phase.skills.length > 0 && (
                  <section className="glass-panel p-8 border border-slate-800">
                     <h3 className="text-xl font-bold text-white mb-6">Skills You'll Gain</h3>
                     <div className="flex flex-wrap gap-2">
                        {phase.skills.map((skill: string, i: number) => (
                           <span key={i} className="px-3 py-1.5 rounded-lg bg-emerald-500/10 text-emerald-400 text-sm font-medium border border-emerald-500/20">
                              {skill}
                           </span>
                        ))}
                     </div>
                  </section>
                )}
             </div>

             <div className="space-y-6">
                <div className="glass-panel p-6 border border-slate-800 text-center flex flex-col items-center">
                   <h4 className="text-lg font-bold text-white mb-2">Phase Validation</h4>
                   <p className="text-slate-400 text-sm mb-6">
                      Complete learning modules externally, then pass the strict Adaptive Assessment to unlock the next track.
                   </p>
                   
                   {!isLocked ? (
                      <Link 
                        href={`/phase/${id}/test`}
                        className={`w-full py-4 rounded-xl font-bold shadow-lg transition flex items-center justify-center gap-2 ${
                           isCompleted 
                           ? "bg-emerald-600 hover:bg-emerald-500 shadow-emerald-500/20 text-white"
                           : "bg-blue-600 hover:bg-blue-500 shadow-blue-500/20 text-white"
                        }`}
                      >
                         <PlayCircle className="w-5 h-5" /> 
                         {isCompleted ? "Re-Take Test" : "Begin Assessment"}
                      </Link>
                   ) : (
                      <button disabled className="w-full py-4 rounded-xl font-bold bg-slate-800 text-slate-500 cursor-not-allowed flex items-center justify-center gap-2 border border-slate-700">
                         <Lock className="w-5 h-5" /> Locked
                      </button>
                   )}
                </div>
             </div>
          </div>
       </div>
    </DashboardLayout>
  );
}
