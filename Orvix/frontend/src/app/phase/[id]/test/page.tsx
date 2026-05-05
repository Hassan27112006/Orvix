"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { roadmapService } from "@/services/roadmap.service";
import DashboardLayout from "@/components/DashboardLayout";
import { ChevronRight, ChevronLeft, Send, CheckCircle, XCircle, Code2, AlertTriangle, PlayCircle, BookOpen, Loader2 } from "lucide-react";
import toast from "react-hot-toast";


interface Question {
  index: number;
  type: string;
  topic: string;
  question: string;
  options?: string[];
  points: number;
}

export default function AdaptiveTest() {
  const { id } = useParams();
  const router = useRouter();

  const [testData, setTestData] = useState<any>(null);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [loading, setLoading] = useState(true);
  
  // State: mapped by question index
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [currentIndex, setCurrentIndex] = useState(0);

  // Result state
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<any>(null);

  useEffect(() => {
    roadmapService.completePhase(Number(id))
      .then((res: any) => {
        setTestData(res);
        setQuestions(res.questions || []);
      })
      .catch((e: any) => {
        const detail = e.response?.data?.detail;
        if (typeof detail === "object" && detail?.error) {
          toast.error(detail.error);
        } else {
          toast.error(typeof detail === "string" ? detail : "Failed to generate test. Phase may be locked.");
        }
        router.push(`/phase/${id}`);
      })
      .finally(() => setLoading(false));
  }, [id, router]);


  const handleOptionSelect = (qIndex: number, option: string) => {
    setAnswers(prev => ({ ...prev, [qIndex]: option }));
  };

  const handleTextChange = (qIndex: number, text: string) => {
    setAnswers(prev => ({ ...prev, [qIndex]: text }));
  };

  const handleSubmit = async () => {
    const unansweredCount = questions.length - Object.keys(answers).length;
    if (unansweredCount > 0) {
      if (!window.confirm(`You have ${unansweredCount} unanswered questions. Submit anyway?`)) {
        return;
      }
    }

    setIsSubmitting(true);
    const mappedAnswers = Object.entries(answers).map(([key, val]) => ({
      index: Number(key),
      answer: val
    }));

    try {
      const res = await roadmapService.submitTest(Number(id), mappedAnswers);

      setResult(res);
      toast.success(res.passed ? "Phase passed! 🎉" : "Assessment complete. Review weak areas and retry!");
    } catch (e: any) {
      toast.error(e.response?.data?.detail || "Submission failed.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRetry = async () => {
    setIsSubmitting(true);
    try {
      await roadmapService.retryTest(Number(id));

      window.location.reload();
    } catch(e: any) {
      const detail = e.response?.data?.detail;
      if (typeof detail === "object" && detail?.error) {
        toast.error(detail.error);
      } else {
        toast.error(typeof detail === "string" ? detail : "Could not retry the phase.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
         <div className="flex flex-col items-center justify-center min-h-[60vh]">
            <Code2 className="w-12 h-12 text-blue-500 animate-bounce mb-4" />
            <h2 className="text-xl font-bold text-white mb-2">Generating Adaptive Test...</h2>
            <p className="text-slate-400">Calibrating questions to your past performance.</p>
         </div>
      </DashboardLayout>
    );
  }

  if (result) {
    const isSuccess = result.passed;
    return (
      <DashboardLayout>
        <div className="max-w-4xl mx-auto space-y-8 animate-in slide-in-from-bottom-8 duration-500 pb-12">
           <div className={`glass-panel p-10 text-center border ${isSuccess ? 'border-emerald-500/50 shadow-emerald-500/20' : 'border-red-500/50 shadow-red-500/20'} shadow-[0_0_50px_rgba(0,0,0,0)] relative overflow-hidden`}>
              <div className={`absolute -top-10 -right-10 w-40 h-40 rounded-full blur-3xl opacity-20 pointer-events-none ${isSuccess ? 'bg-emerald-500' : 'bg-red-500'}`} />
              
              {isSuccess ? 
                <CheckCircle className="w-20 h-20 text-emerald-400 mx-auto mb-6" /> : 
                <XCircle className="w-20 h-20 text-red-400 mx-auto mb-6" />
              }
              
              <h1 className="text-4xl font-black text-white mb-2">
                {isSuccess ? "Phase Mastered!" : "Don't Give Up!"}
              </h1>
              <p className="text-xl text-slate-300 font-medium mb-6">
                You scored <span className={isSuccess ? "text-emerald-400 font-bold" : "text-red-400 font-bold"}>{result.score}%</span>
                <span className="text-slate-500 text-base ml-2">(Pass threshold: {result.pass_threshold || 75}%)</span>
              </p>

              <div className="bg-slate-900/50 rounded-xl p-6 mb-8 inline-block text-left border border-slate-800">
                <p className="text-slate-400 italic">"{result.overall_feedback}"</p>
              </div>

              {!isSuccess && result.weak_topics?.length > 0 && (
                <div className="bg-red-500/5 border border-red-500/20 rounded-xl p-6 mb-8 text-left">
                   <h3 className="text-red-400 font-bold flex items-center gap-2 mb-3">
                     <AlertTriangle className="w-5 h-5" /> You Need Improvement in These Areas
                   </h3>
                   <ul className="list-disc list-inside text-red-200 space-y-1">
                     {result.weak_topics.map((t: string, i: number) => <li key={i}>{t}</li>)}
                   </ul>
                </div>
              )}

              {isSuccess && result.strong_topics?.length > 0 && (
                <div className="bg-emerald-500/5 border border-emerald-500/20 rounded-xl p-6 mb-8 text-left">
                   <h3 className="text-emerald-400 font-bold flex items-center gap-2 mb-3">
                     <CheckCircle className="w-5 h-5" /> Strong Areas
                   </h3>
                   <ul className="list-disc list-inside text-emerald-200 space-y-1">
                     {result.strong_topics.map((t: string, i: number) => <li key={i}>{t}</li>)}
                   </ul>
                </div>
              )}

              {result.next_phase_unlocked && (
                <div className="bg-blue-500/5 border border-blue-500/20 rounded-xl p-4 mb-8 text-center">
                   <p className="text-blue-400 font-bold">🔓 Next phase has been unlocked!</p>
                </div>
              )}

              {result.extra_practice_available && (
                <div className="bg-amber-500/5 border border-amber-500/20 rounded-xl p-6 mb-8 text-left">
                   <h3 className="text-amber-400 font-bold flex items-center gap-2 mb-3">
                     <BookOpen className="w-5 h-5" /> Review & Practice
                   </h3>
                   <p className="text-slate-300 text-sm">Focus on your weak areas listed above. Return to the phase detail page and review the topics before your next attempt.</p>
                </div>
              )}

              <div className="flex items-center justify-center gap-4">
                  <button 
                     onClick={() => router.push("/roadmap")}
                     className="px-6 py-3 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-white font-medium transition"
                  >
                     Return to Roadmap
                  </button>

                 
                 {!isSuccess && (
                   <button 
                      onClick={handleRetry}
                      disabled={isSubmitting || result.attempts_remaining === 0}
                      className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-bold inline-flex items-center gap-2 transition shadow-lg shadow-blue-500/20"
                   >
                     <PlayCircle className="w-5 h-5" /> Retry Phase ({result.attempts_remaining} left)
                   </button>
                 )}
              </div>
           </div>
        </div>
      </DashboardLayout>
    );
  }

  const currentQ = questions[currentIndex];
  if (!currentQ) return null;

  return (
    <DashboardLayout>
       <div className="max-w-4xl mx-auto flex flex-col min-h-[75vh]">
         {/* Top Header / Stats */}
         <div className="flex items-center justify-between bg-slate-900 border border-slate-800 px-6 py-4 rounded-t-xl">
           <div className="font-bold text-slate-300">
              Question {currentIndex + 1} <span className="text-slate-500">/ {questions.length}</span>
           </div>
           <div className="flex items-center gap-4">
              <span className="text-sm font-medium text-slate-500">
                {currentQ.points} Points • {currentQ.topic}
              </span>
              {testData?.attempt_number && (
                <span className="text-xs px-2 py-1 bg-slate-800 rounded-md text-slate-400 border border-slate-700">
                  Attempt {testData.attempt_number}
                </span>
              )}
           </div>
         </div>

         {/* Progress Bar Line */}
         <div className="h-1 w-full bg-slate-800">
           <div 
             className="h-full bg-blue-500 transition-all duration-300"
             style={{ width: `${((currentIndex + 1) / questions.length) * 100}%` }}
           />
         </div>

         {/* Question Area */}
         <div className="flex-1 glass-panel rounded-b-xl rounded-t-none border-t-0 p-8 flex flex-col">
           <div className="mb-8">
              <span className="inline-block px-3 py-1 bg-blue-500/10 text-blue-400 text-xs font-bold uppercase rounded-md mb-4 border border-blue-500/20">
                 {currentQ.type}
              </span>
              <h2 className="text-2xl font-semibold text-white leading-relaxed">
                 {currentQ.question}
              </h2>
           </div>

           <div className="flex-1 w-full">
             {/* Render MCQ Option Blocks */}
             {currentQ.type === "mcq" && currentQ.options && (
                <div className="space-y-3">
                   {currentQ.options.map((opt, i) => {
                     const isSelected = answers[currentQ.index] === opt;
                     return (
                       <button
                         key={i}
                         onClick={() => handleOptionSelect(currentQ.index, opt)}
                         className={`w-full text-left p-4 rounded-xl border-2 transition-all flex items-center ${
                           isSelected 
                           ? "border-blue-500 bg-blue-500/10 text-white" 
                           : "border-slate-800 bg-slate-900/50 text-slate-300 hover:border-slate-700 hover:bg-slate-800"
                         }`}
                       >
                          <div className={`w-5 h-5 rounded-full border-2 mr-4 flex-shrink-0 flex items-center justify-center ${isSelected ? "border-blue-400" : "border-slate-600"}`}>
                             {isSelected && <div className="w-2.5 h-2.5 rounded-full bg-blue-400" />}
                          </div>
                          {opt}
                       </button>
                     );
                   })}
                </div>
             )}

             {/* Render Short Answer Editor */}
             {(currentQ.type === "definition" || currentQ.type === "short_answer" || currentQ.type === "short-answer") && (
               <textarea
                 value={answers[currentQ.index] || ""}
                 onChange={(e) => handleTextChange(currentQ.index, e.target.value)}
                 placeholder="Type your response here..."
                 className="w-full h-48 bg-slate-900 border border-slate-800 rounded-xl p-4 text-slate-200 outline-none focus:border-blue-500 resize-none"
               />
             )}

             {/* Render Code Text Answer */}
              {currentQ.type === "coding" && (
                 <div className="w-full">
                   <textarea
                     value={answers[currentQ.index] || ""}
                     onChange={(e) => handleTextChange(currentQ.index, e.target.value)}
                     placeholder="Write your code here..."
                     className="w-full h-[300px] bg-slate-900 border border-slate-800 rounded-xl p-4 text-slate-200 outline-none focus:border-blue-500 resize-none font-mono text-sm"
                   />
                 </div>
              )}

           </div>

           {/* Navigation Controls */}
           <div className="mt-10 flex items-center justify-between pt-6 border-t border-slate-800">
             <button
                onClick={() => setCurrentIndex(prev => Math.max(0, prev - 1))}
                disabled={currentIndex === 0}
                className="flex items-center gap-2 px-6 py-3 rounded-xl font-medium text-slate-400 hover:text-white hover:bg-slate-800 disabled:opacity-30 transition-colors"
             >
                <ChevronLeft className="w-5 h-5" /> Previous
             </button>

             {currentIndex === questions.length - 1 ? (
               <button
                  onClick={handleSubmit}
                  disabled={isSubmitting}
                  className="flex items-center gap-2 px-8 py-3 rounded-xl font-bold bg-emerald-600 hover:bg-emerald-500 text-white disabled:opacity-50 transition-colors shadow-lg shadow-emerald-500/20"
               >
                  {isSubmitting ? "Grading..." : "Submit Answers"} <Send className="w-4 h-4 ml-1" />
               </button>
             ) : (
               <button
                  onClick={() => setCurrentIndex(prev => Math.min(questions.length - 1, prev + 1))}
                  className="flex items-center gap-2 px-8 py-3 rounded-xl font-bold bg-blue-600 hover:bg-blue-500 text-white transition-colors"
               >
                  Next <ChevronRight className="w-5 h-5" />
               </button>
             )}
           </div>
         </div>
       </div>
    </DashboardLayout>
  );
}
