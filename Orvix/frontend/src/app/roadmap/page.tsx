"use client";

import { useEffect, useState } from "react";
import { roadmapService, AdaptiveRoadmap, Phase } from "@/services/roadmap.service";
import DashboardLayout from "@/components/DashboardLayout";
import Link from "next/link";
import { FileCode2, Loader2, Lock, CheckCircle, ChevronRight, Star, Target, Zap } from "lucide-react";
import toast from "react-hot-toast";

const DIFFICULTY_COLOR: Record<string, string> = {
  easy: "text-green-400 bg-green-400/10 border-green-400/20",
  medium: "text-yellow-400 bg-yellow-400/10 border-yellow-400/20",
  hard: "text-red-400 bg-red-400/10 border-red-400/20",
};

const STATUS_ICON = (status: Phase["status"]) => {
  if (status === "completed") return <CheckCircle className="w-5 h-5 text-green-400" />;
  if (status === "locked") return <Lock className="w-5 h-5 text-gray-600" />;
  return <Zap className="w-5 h-5 text-purple-400" />;
};

export default function RoadmapPage() {
  const [loading, setLoading] = useState(true);
  const [roadmap, setRoadmap] = useState<AdaptiveRoadmap | null>(null);

  useEffect(() => {
    roadmapService.getActive()
      .then(setRoadmap)
      .catch(() => setRoadmap(null))
      .finally(() => setLoading(false));
  }, []);

  const currentPhase = roadmap?.phases?.find(
    (p) => p.status === "unlocked" || p.status === "in_progress"
  );
  const completedCount = roadmap?.phases?.filter((p) => p.status === "completed").length ?? 0;
  const totalPhases = roadmap?.phases?.length ?? 0;
  const progressPct = totalPhases > 0 ? Math.round((completedCount / totalPhases) * 100) : 0;

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto pb-10">
        {loading ? (
          <div className="flex items-center justify-center min-h-[60vh]">
            <Loader2 className="w-12 h-12 text-purple-500 animate-spin" />
          </div>
        ) : !roadmap ? (
          /*─── Empty state ─────────────────────────────────────*/
          <div className="flex flex-col items-center justify-center min-h-[60vh] text-center px-4">
            <div className="glass-panel p-12 md:p-20 flex flex-col items-center border border-white/5 rounded-3xl bg-[#111113]/50 shadow-2xl w-full max-w-2xl">
              <div className="h-24 w-24 bg-purple-500/20 rounded-full flex items-center justify-center mb-6">
                <Target className="w-12 h-12 text-purple-400" />
              </div>
              <h2 className="text-3xl font-bold bg-gradient-to-r from-purple-400 to-purple-200 bg-clip-text text-transparent mb-4">
                No Roadmap Yet
              </h2>
              <p className="text-gray-400 text-lg max-w-lg mb-8 leading-relaxed">
                Generate your personalized AI learning roadmap and get a custom step-by-step career plan built just for you.
              </p>
              <Link
                href="/roadmap/generate"
                className="group px-8 py-4 bg-purple-600 hover:bg-purple-500 text-white font-bold rounded-xl transition-all shadow-[0_0_20px_rgba(124,58,237,0.3)] hover:shadow-[0_0_30px_rgba(124,58,237,0.5)]"
              >
                <span className="flex items-center gap-2">
                  Generate AI Roadmap <FileCode2 className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                </span>
              </Link>
            </div>
          </div>
        ) : (
          /*─── Roadmap view ───────────────────────────────────*/
          <div className="animate-in fade-in duration-500 space-y-6">
            {/* Header */}
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1">
                <p className="text-xs text-gray-500 uppercase tracking-widest mb-1">Your Roadmap</p>
                <h1 className="text-3xl font-bold">{roadmap.career_goal}</h1>
                <p className="text-gray-400 mt-1 text-sm">{roadmap.experience_level} level · {totalPhases} phases</p>
              </div>
              <Link
                href="/roadmap/generate"
                className="flex-shrink-0 px-4 py-2 rounded-lg border border-white/10 text-sm text-gray-400 hover:text-white hover:border-purple-500/50 transition-all"
              >
                Regenerate
              </Link>
            </div>

            {/* Overall progress */}
            <div className="glass-panel p-5 rounded-xl border border-white/5">
              <div className="flex justify-between text-sm mb-2">
                <span className="text-gray-400 font-medium">Overall Progress</span>
                <span className="font-bold text-purple-400">{completedCount}/{totalPhases} phases</span>
              </div>
              <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-purple-600 to-purple-400 rounded-full transition-all duration-700"
                  style={{ width: `${progressPct}%` }}
                />
              </div>
              <p className="text-xs text-gray-500 mt-2">{progressPct}% complete</p>
            </div>

            {/* Current Phase Spotlight */}
            {currentPhase && (
              <div className="relative overflow-hidden rounded-2xl border border-purple-500/30 bg-gradient-to-br from-purple-600/10 to-transparent p-6">
                <div className="absolute top-0 right-0 w-64 h-64 bg-purple-500/5 blur-3xl rounded-full pointer-events-none" />
                <p className="text-xs text-purple-400 uppercase tracking-widest font-medium mb-2">Currently Active</p>
                <h2 className="text-2xl font-bold mb-1">{currentPhase.name}</h2>
                <div className="flex flex-wrap gap-2 mb-4">
                  <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${DIFFICULTY_COLOR[currentPhase.difficulty] || DIFFICULTY_COLOR.medium}`}>
                    {currentPhase.difficulty}
                  </span>
                  {currentPhase.estimated_duration && (
                    <span className="text-xs px-2 py-0.5 rounded-full border border-white/10 text-gray-400">
                      {currentPhase.estimated_duration}
                    </span>
                  )}
                </div>

                {/* Topics */}
                <div className="mb-5">
                  <p className="text-xs text-gray-500 uppercase tracking-wider mb-2">Topics to learn</p>
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                    {currentPhase.topics.map((topic, i) => (
                      <div key={i} className="flex items-center gap-2 bg-white/5 rounded-lg px-3 py-2 text-sm text-gray-300">
                        <div className="w-1.5 h-1.5 rounded-full bg-purple-400 flex-shrink-0" />
                        {topic}
                      </div>
                    ))}
                  </div>
                </div>

                <Link href={`/phase/${currentPhase.id}`}>
                  <button className="w-full sm:w-auto px-8 py-3 bg-purple-600 hover:bg-purple-500 text-white font-bold rounded-xl transition-all flex items-center gap-2 shadow-[0_0_20px_rgba(124,58,237,0.3)]">
                    Start Learning This Phase <ChevronRight className="w-4 h-4" />
                  </button>
                </Link>
              </div>
            )}

            {/* All Phases list */}
            <div>
              <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wide mb-3">All Phases</h3>
              <div className="space-y-2">
                {roadmap.phases.map((phase) => (
                  <div
                    key={phase.id}
                    className={`flex items-center gap-4 p-4 rounded-xl border transition-all ${
                      phase.status === "completed"
                        ? "border-green-500/20 bg-green-500/5"
                        : phase.status === "locked"
                        ? "border-white/5 bg-white/[0.02] opacity-60 cursor-not-allowed"
                        : "border-purple-500/30 bg-purple-500/5 cursor-pointer hover:border-purple-500/50"
                    }`}
                  >
                    <div className="flex-shrink-0">{STATUS_ICON(phase.status)}</div>
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-sm">{phase.name}</p>
                      <p className="text-xs text-gray-500">{phase.topics.length} topics</p>
                    </div>
                    {phase.status === "completed" && phase.best_score != null && (
                      <span className="flex items-center gap-1 text-xs text-green-400 font-medium">
                        <Star className="w-3 h-3" /> {phase.best_score}%
                      </span>
                    )}
                    {(phase.status === "unlocked" || phase.status === "in_progress") && (
                      <Link href={`/phase/${phase.id}`}>
                        <ChevronRight className="w-4 h-4 text-purple-400" />
                      </Link>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Completion state */}
            {completedCount === totalPhases && totalPhases > 0 && (
              <div className="text-center p-8 rounded-2xl border border-green-500/30 bg-green-500/5">
                <CheckCircle className="w-12 h-12 text-green-400 mx-auto mb-3" />
                <h3 className="text-xl font-bold text-green-400 mb-2">🎉 Roadmap Complete!</h3>
                <p className="text-gray-400">You've completed all phases. Consider generating a new advanced roadmap.</p>
              </div>
            )}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
