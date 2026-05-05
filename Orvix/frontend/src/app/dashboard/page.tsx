'use client';
import React, { useEffect, useState } from 'react';
import DashboardLayout from '@/components/DashboardLayout';
import { Card } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { useAuthStore } from '@/store/authStore';
import { roadmapService, AdaptiveRoadmap } from '@/services/roadmap.service';
import Link from 'next/link';
import { Map, Sparkles, ArrowRight, BookOpen, CheckCircle, Lock, Zap, BarChart3 } from 'lucide-react';

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [roadmap, setRoadmap] = useState<AdaptiveRoadmap | null>(null);
  const [loadingRoadmap, setLoadingRoadmap] = useState(true);

  useEffect(() => {
    roadmapService.getActive()
      .then(setRoadmap)
      .catch(() => setRoadmap(null))
      .finally(() => setLoadingRoadmap(false));
  }, []);

  const completedPhases = roadmap?.phases?.filter(p => p.status === 'completed').length ?? 0;
  const totalPhases = roadmap?.phases?.length ?? 0;
  const progressPct = totalPhases > 0 ? Math.round((completedPhases / totalPhases) * 100) : 0;
  const currentPhase = roadmap?.phases?.find(p => p.status === 'unlocked' || p.status === 'in_progress');
  const totalTopics = roadmap?.phases?.reduce((acc, p) => acc + (p.topics?.length ?? 0), 0) ?? 0;

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto pb-10">
        <h1 className="text-3xl font-bold mb-2">Welcome back, {user?.full_name?.split(' ')[0] || 'Explorer'} 👋</h1>
        <p className="text-gray-400 mb-8">Let's continue your journey to success.</p>

        {loadingRoadmap ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8 animate-pulse">
            <div className="col-span-2 h-40 bg-white/5 rounded-2xl" />
            <div className="h-40 bg-white/5 rounded-2xl" />
          </div>
        ) : !roadmap ? (
          /* ── Empty state ──────────────────────────── */
          <Card className="flex flex-col items-center justify-center py-16 px-8 text-center border-dashed border-white/10 mb-8">
            <div className="w-16 h-16 rounded-2xl bg-purple-500/10 flex items-center justify-center mb-5">
              <Map className="w-8 h-8 text-purple-400" />
            </div>
            <h2 className="text-xl font-bold mb-2">No roadmap yet</h2>
            <p className="text-gray-400 text-sm mb-6 max-w-md">
              Generate your personalized AI roadmap and get a step-by-step career plan tailored just for you.
            </p>
            <Link href="/roadmap/generate">
              <Button className="gap-2">
                <Sparkles className="w-4 h-4" />
                Generate My Roadmap
              </Button>
            </Link>
          </Card>
        ) : (
          /* ── Roadmap overview ────────────────────── */
          <>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
              {/* Progress card */}
              <Card className="col-span-1 md:col-span-2 relative overflow-hidden flex flex-col justify-between hover:border-purple-500/30 transition-colors">
                <div className="absolute top-0 right-0 w-48 h-48 bg-purple-500/10 blur-3xl rounded-full pointer-events-none" />
                <div className="z-10">
                  <p className="text-xs text-gray-400 font-medium mb-1 uppercase tracking-widest">Your Roadmap</p>
                  <h2 className="text-2xl font-bold mb-1">{roadmap.career_goal}</h2>
                  <p className="text-xs text-gray-500 mb-5">{roadmap.experience_level} · {totalPhases} phases</p>
                </div>
                <div className="z-10">
                  <div className="flex justify-between items-end mb-2">
                    <span className="text-xs text-gray-400 tracking-wide font-medium">{progressPct}% Complete</span>
                    <span className="text-xs text-gray-500">{completedPhases}/{totalPhases} phases</span>
                  </div>
                  <div className="h-2 bg-[#111113] rounded-full overflow-hidden border border-white/5">
                    <div
                      className="h-full bg-gradient-to-r from-purple-600 to-purple-400 shadow-[0_0_10px_#7C3AED] transition-all"
                      style={{ width: `${progressPct}%` }}
                    />
                  </div>
                </div>
              </Card>

              {/* Current phase card */}
              <Card className="flex flex-col justify-between hover:border-purple-500/30 transition-colors">
                <div>
                  <p className="text-xs text-gray-400 font-medium mb-1 uppercase tracking-widest">
                    {currentPhase ? 'Active Phase' : completedPhases === totalPhases ? 'Roadmap Complete!' : 'Next Phase'}
                  </p>
                  {currentPhase ? (
                    <>
                      <h2 className="text-lg font-bold mb-2 line-clamp-2">{currentPhase.name}</h2>
                      {currentPhase.topics?.slice(0, 3).map((t, i) => (
                        <p key={i} className="text-xs text-gray-500 flex items-center gap-1 mb-1">
                          <BookOpen className="w-3 h-3 inline text-purple-400" /> {t}
                        </p>
                      ))}
                    </>
                  ) : completedPhases === totalPhases ? (
                    <div className="flex items-center gap-2 text-green-400">
                      <CheckCircle className="w-5 h-5" />
                      <span className="font-bold">All phases done!</span>
                    </div>
                  ) : (
                    <p className="text-gray-500 text-sm">Generate a roadmap to unlock phases.</p>
                  )}
                </div>
                {currentPhase && (
                  <Link href={`/phase/${currentPhase.id}`} className="mt-4">
                    <Button size="sm" fullWidth className="gap-2">
                      Continue <ArrowRight className="w-3 h-3" />
                    </Button>
                  </Link>
                )}
              </Card>
            </div>

            {/* Phase progress list */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <Card className="col-span-1 lg:col-span-2">
                <p className="text-xs text-gray-400 font-medium mb-4 uppercase tracking-widest">Phase Overview</p>
                <div className="space-y-2">
                  {roadmap.phases.map((phase) => (
                    <div key={phase.id} className={`flex items-center gap-3 p-3 rounded-xl transition-colors ${
                      phase.status === 'completed' ? 'bg-green-500/5' :
                      phase.status === 'locked' ? 'opacity-50' :
                      'bg-purple-500/5'
                    }`}>
                      {phase.status === 'completed' ? (
                        <CheckCircle className="w-4 h-4 text-green-400 flex-shrink-0" />
                      ) : phase.status === 'locked' ? (
                        <Lock className="w-4 h-4 text-gray-600 flex-shrink-0" />
                      ) : (
                        <Zap className="w-4 h-4 text-purple-400 flex-shrink-0" />
                      )}
                      <span className="text-sm font-medium flex-1 truncate">{phase.name}</span>
                      <span className="text-xs text-gray-500">{phase.topics?.length ?? 0} topics</span>
                      {phase.best_score != null && (
                        <span className={`text-xs font-bold ${phase.best_score >= 75 ? 'text-green-400' : 'text-yellow-400'}`}>
                          {phase.best_score}%
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </Card>

              <Card className="flex flex-col">
                <p className="text-xs text-gray-400 font-medium mb-4 uppercase tracking-widest">Stats</p>
                <div className="flex items-end gap-3 mb-6">
                  <span className="text-5xl font-bold">{totalTopics}</span>
                  <span className="text-xs bg-purple-500/10 text-purple-400 px-2 py-0.5 rounded-full font-bold mb-2">Topics</span>
                </div>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-400">Total Phases</span>
                    <span className="font-semibold">{totalPhases}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Completed</span>
                    <span className="font-semibold text-green-400">{completedPhases}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Remaining</span>
                    <span className="font-semibold">{totalPhases - completedPhases}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Level</span>
                    <span className="font-semibold text-purple-400">{roadmap.experience_level}</span>
                  </div>
                </div>
                <Link href="/mentor/chat" className="mt-auto pt-4">
                  <Button size="sm" variant="secondary" fullWidth className="gap-2">
                    <Sparkles className="w-3 h-3" /> Ask AI Mentor
                  </Button>
                </Link>
              </Card>
            </div>
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
