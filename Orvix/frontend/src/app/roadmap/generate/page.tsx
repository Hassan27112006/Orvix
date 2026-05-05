"use client";

import { useState } from "react";
import DashboardLayout from "@/components/DashboardLayout";
import { roadmapService } from "@/services/roadmap.service";
import { useRouter } from "next/navigation";
import { BrainCircuit, Target, ArrowRight, CheckCircle, AlertTriangle } from "lucide-react";
import toast from "react-hot-toast";

const GENERATION_STEPS = [
  "Analyzing career path requirements...",
  "Mapping industry skill demands...",
  "AI calibrating difficulty levels...",
  "Structuring phase curriculum...",
  "Finalizing your personalized roadmap...",
];

export default function GenerateRoadmap() {
  const router = useRouter();
  const [goal, setGoal] = useState("");
  const [level, setLevel] = useState("Beginner");

  const [isGenerating, setIsGenerating] = useState(false);
  const [progressMsg, setProgressMsg] = useState("Initializing AI Engine...");
  const [progressPct, setProgressPct] = useState(0);
  const [errorMsg, setErrorMsg] = useState("");

  const handleGenerate = async () => {
    if (!goal.trim()) {
      toast.error("Please enter a valid career goal.");
      return;
    }

    setIsGenerating(true);
    setErrorMsg("");
    setProgressPct(10);
    setProgressMsg(GENERATION_STEPS[0]);

    // Animate progress messages during AI call
    let step = 0;
    const msgInterval = setInterval(() => {
      step = Math.min(step + 1, GENERATION_STEPS.length - 1);
      setProgressMsg(GENERATION_STEPS[step]);
      setProgressPct((prev) => Math.min(85, prev + 12));
    }, 4000);

    try {
      const response = await roadmapService.generate(goal, level);

      clearInterval(msgInterval);

      if (response.status === "completed" && response.phases && response.phases.length > 0) {
        setProgressPct(100);
        setProgressMsg("Roadmap Complete!");
        toast.success("Your AI roadmap is ready!");
        setTimeout(() => router.push("/roadmap"), 1000);
      } else {
        // Fallback: generation returned but empty — still redirect
        setProgressPct(100);
        setProgressMsg("Roadmap generated!");
        toast.success("Roadmap created. Redirecting...");
        setTimeout(() => router.push("/roadmap"), 1000);
      }
    } catch (e: any) {
      clearInterval(msgInterval);
      const detail = e.response?.data?.detail;
      const msg = typeof detail === "string" ? detail : "Failed to generate roadmap. Please try again.";
      setErrorMsg(msg);
      toast.error(msg);
      setIsGenerating(false);
      setProgressPct(0);
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-3xl mx-auto pt-10">
        {!isGenerating ? (
          <div className="glass-panel p-10 flex flex-col items-center text-center animate-in fade-in zoom-in-95 duration-500">
            <div className="w-16 h-16 bg-purple-500/20 rounded-2xl flex items-center justify-center mb-6 border border-purple-500/50 shadow-[0_0_30px_rgba(124,58,237,0.3)]">
              <Target className="w-8 h-8 text-purple-400" />
            </div>
            <h1 className="text-3xl font-bold text-white mb-3">What do you want to become?</h1>
            <p className="text-gray-400 mb-10 max-w-lg">
              Enter your dream role and experience level. Our Adaptive AI will construct a
              custom curriculum strictly tailored to market demands.
            </p>

            {errorMsg && (
              <div className="w-full mb-6 flex items-center gap-2 bg-red-500/10 border border-red-500/30 text-red-400 rounded-xl px-4 py-3 text-sm">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                {errorMsg}
              </div>
            )}

            <div className="w-full space-y-6 text-left">
              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-2">Target Title</label>
                <input
                  type="text"
                  value={goal}
                  onChange={(e) => setGoal(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleGenerate()}
                  placeholder="e.g., Senior MLOps Engineer"
                  className="w-full bg-[#111113] border border-white/10 px-5 py-4 rounded-xl text-white outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-all"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-2">Current Experience</label>
                <div className="grid grid-cols-3 gap-4">
                  {["Beginner", "Intermediate", "Advanced"].map(lvl => (
                    <button
                      key={lvl}
                      onClick={() => setLevel(lvl)}
                      className={`py-3 px-4 rounded-xl font-medium border text-sm transition-all ${
                        level === lvl
                        ? "bg-purple-600/20 border-purple-500 text-purple-400"
                        : "bg-[#111113] border-white/5 text-gray-400 hover:border-white/20"
                      }`}
                    >
                      {lvl}
                    </button>
                  ))}
                </div>
              </div>

              <button
                onClick={handleGenerate}
                className="w-full mt-6 bg-gradient-to-r from-purple-600 to-purple-400 hover:from-purple-500 hover:to-purple-300 text-white font-bold py-4 rounded-xl shadow-lg flex items-center justify-center gap-2 transition-transform hover:scale-[1.02]"
              >
                Generate AI Curriculum <ArrowRight className="w-5 h-5" />
              </button>
            </div>
          </div>
        ) : (
          <div className="glass-panel p-16 flex flex-col items-center text-center animate-in fade-in duration-500 min-h-[400px] justify-center">
            {progressPct < 100 ? (
              <BrainCircuit className="w-20 h-20 text-purple-400 mb-8 animate-pulse drop-shadow-[0_0_20px_rgba(124,58,237,0.6)]" />
            ) : (
              <CheckCircle className="w-20 h-20 text-green-400 mb-8 drop-shadow-[0_0_20px_rgba(34,197,94,0.6)]" />
            )}
            <h2 className="text-2xl font-bold text-white mb-2">{progressMsg}</h2>
            <p className="text-gray-400 mb-8 text-sm max-w-sm">
              {progressPct < 100
                ? "Synthesizing global industry requirements and mapping out your personalized learning trajectory."
                : "Redirecting you to your roadmap..."}
            </p>

            {/* Progress Bar */}
            <div className="w-full max-w-md bg-[#111113] h-3 rounded-full overflow-hidden border border-white/5">
              <div
                className="h-full bg-gradient-to-r from-purple-600 to-purple-400 transition-all duration-700 ease-out"
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <p className="mt-3 text-purple-400 font-mono font-bold">{progressPct}%</p>

            {progressPct < 90 && (
              <p className="mt-6 text-xs text-slate-600">
                AI generation takes 15–60 seconds. Please wait...
              </p>
            )}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
