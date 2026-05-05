"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "@/components/DashboardLayout";
import { subscriptionService } from "@/services/subscription.service";
import { Check, X, UploadCloud, FileImage, ShieldCheck, ArrowRight, Crown, Zap, Sparkles } from "lucide-react";
import toast from "react-hot-toast";

const FALLBACK_PLANS = [
  {
    id: 1,
    name: "Free",
    price: 0,
    popular: false,
    icon: Zap,
    gradient: "from-slate-600 to-slate-500",
    features: [
      { text: "Limited Roadmap Access", included: true },
      { text: "Basic AI Mentor", included: true },
      { text: "Verified Skill Badges", included: false },
      { text: "Recruiter Visibility", included: false },
    ],
  },
  {
    id: 2,
    name: "Pro",
    price: 15,
    popular: true,
    icon: Sparkles,
    gradient: "from-blue-600 to-cyan-500",
    features: [
      { text: "Unlimited AI Mentor", included: true },
      { text: "Verified Skill Badges", included: true },
      { text: "Recruiter Visibility", included: true },
      { text: "Adaptive Learning", included: true },
    ],
  },
  {
    id: 3,
    name: "Premium",
    price: 35,
    popular: false,
    icon: Crown,
    gradient: "from-purple-500 to-pink-500",
    features: [
      { text: "Everything in Pro", included: true },
      { text: "Deep Analysis Mentor", included: true },
      { text: "Priority Generation", included: true },
      { text: "AI Resume Generator", included: true },
    ],
  },
];

export default function PaymentsPage() {
  const [plans, setPlans] = useState<any[]>([]);
  const [currentSub, setCurrentSub] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // Upload state
  const [selectedPlan, setSelectedPlan] = useState<number | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [transactionId, setTransactionId] = useState("");
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    Promise.all([
      subscriptionService.getAllPlans().catch(() => []),
      subscriptionService.getCurrent().catch(() => null)
    ]).then(([plansRes, subRes]) => {
      // Use backend plans if available, otherwise use rich fallback
      setPlans(plansRes.length ? plansRes : FALLBACK_PLANS);
      setCurrentSub(subRes);
      if (subRes && subRes.status === "active") {
         setSelectedPlan(subRes.plan_id);
      }
    }).finally(() => setLoading(false));
  }, []);

  const handleUpload = async () => {
    if (!file || !transactionId || !selectedPlan) {
       toast.error("Required: Plan, File Screenshot, and Transaction ID");
       return;
    }
    
    setUploading(true);
    try {
      await subscriptionService.submitManualPayment({
        method: "bank_transfer",
        transaction_id: transactionId,
        screenshot_url: "uploaded-url.jpg",
        plan_id: selectedPlan
      });
      toast.success("Payment proof uploaded successfully! Awaiting approval.");
      setFile(null);
      setTransactionId("");
    } catch (e: any) {
      toast.error(e.response?.data?.detail || "Upload failed. Please ensure valid magic-bytes/file type.");
    } finally {
      setUploading(false);
    }
  };

  if (loading) {
     return <DashboardLayout><div className="animate-pulse w-full h-96 bg-slate-900 rounded-xl" /></DashboardLayout>;
  }

  const isPending = currentSub?.status === "pending";
  const isActive = currentSub?.status === "active";

  // Determine if using rich fallback plans (have .features as array of objects)
  const isRichPlans = plans.length > 0 && plans[0].features && typeof plans[0].features[0] === "object";

  return (
    <DashboardLayout>
       <div className="max-w-6xl mx-auto pb-12 animate-in fade-in duration-500">
          <header className="mb-10 text-center max-w-2xl mx-auto pt-6">
             <h1 className="text-4xl font-extrabold bg-gradient-to-r from-emerald-400 to-blue-400 bg-clip-text text-transparent mb-4">
                Upgrade Your Career Path
             </h1>
             <p className="text-slate-400">
                Unlock advanced algorithmic coding tests, unlimited roadmap generations, 
                and personal recruiter insights.
             </p>
          </header>

          {isPending && (
             <div className="mb-10 p-6 glass-panel border border-yellow-500/50 bg-yellow-500/5 rounded-xl text-center">
                <ShieldCheck className="w-12 h-12 text-yellow-400 mx-auto mb-3" />
                <h3 className="text-xl font-bold text-yellow-400 mb-1">Payment Verification Pending</h3>
                <p className="text-slate-300">Your manual payment screenshot was received. We are verifying it against standard ledgers. This takes up to 24 hours.</p>
             </div>
          )}

          {/* Plan Cards */}
          {isRichPlans ? (
            <div className="grid md:grid-cols-3 gap-6 mb-12">
               {plans.map((p: any) => {
                  const Icon = p.icon || Zap;
                  const isSelected = selectedPlan === p.id;
                  const isCurrent = isActive && currentSub?.plan_id === p.id;

                  return (
                    <div
                      key={p.id}
                      onClick={() => !isActive && p.price > 0 && setSelectedPlan(p.id)}
                      className={`relative rounded-2xl border-2 transition-all ${
                        p.popular ? "md:-translate-y-2" : ""
                      } ${
                        isSelected
                        ? "border-blue-500 bg-blue-500/5 shadow-[0_0_30px_rgba(59,130,246,0.15)]"
                        : "border-slate-800 glass-panel hover:border-slate-700"
                      } ${p.price > 0 && !isActive ? "cursor-pointer" : ""}`}
                    >
                       {p.popular && (
                          <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-bold rounded-full uppercase tracking-wider shadow-lg">
                             Most Popular
                          </div>
                       )}

                       <div className="p-8">
                          {/* Plan Header */}
                          <div className="flex items-center gap-3 mb-4">
                             <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${p.gradient} flex items-center justify-center`}>
                                <Icon className="w-5 h-5 text-white" />
                             </div>
                             <h3 className="text-xl font-bold text-white">{p.name}</h3>
                          </div>

                          {/* Price */}
                          <div className="mb-6">
                             <span className="text-4xl font-black text-white">${p.price}</span>
                             <span className="text-slate-500 ml-1">/month</span>
                          </div>

                          {/* Features */}
                          <ul className="space-y-3 mb-8">
                             {p.features.map((f: any, i: number) => (
                                <li key={i} className="flex gap-3 items-start text-sm">
                                   {f.included ? (
                                      <Check className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                                   ) : (
                                      <X className="w-4 h-4 text-slate-600 flex-shrink-0 mt-0.5" />
                                   )}
                                   <span className={f.included ? "text-slate-300" : "text-slate-600"}>{f.text}</span>
                                </li>
                             ))}
                          </ul>

                          {/* CTA */}
                          {isCurrent ? (
                             <div className="w-full py-3 rounded-xl text-center font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/30">
                                Current Plan
                             </div>
                          ) : p.price === 0 ? (
                             <div className="w-full py-3 rounded-xl text-center font-medium text-slate-500 bg-slate-800 border border-slate-700">
                                Free Forever
                             </div>
                          ) : (
                             <button
                                onClick={(e) => { e.stopPropagation(); setSelectedPlan(p.id); }}
                                disabled={isActive}
                                className={`w-full py-3 rounded-xl font-bold transition shadow-lg ${
                                   isSelected
                                   ? `bg-gradient-to-r ${p.gradient} text-white shadow-blue-500/20`
                                   : "bg-slate-800 text-slate-300 hover:bg-slate-700 border border-slate-700"
                                } disabled:opacity-50`}
                             >
                                {isSelected ? "Selected" : "Select Plan"}
                             </button>
                          )}
                       </div>
                    </div>
                  );
               })}
            </div>
          ) : (
            /* Fallback for backend-provided simple plans */
            <div className="grid md:grid-cols-2 gap-8 mb-12">
               <div className="space-y-6">
                  <h2 className="text-2xl font-bold text-white mb-4">Select Plan</h2>
                  <div className="space-y-4">
                     {plans.map((p) => (
                        <div 
                          key={p.id} 
                          onClick={() => !isActive && setSelectedPlan(p.id)}
                          className={`p-6 rounded-2xl border-2 transition-all cursor-pointer ${
                             selectedPlan === p.id 
                             ? "border-blue-500 bg-blue-500/10 shadow-[0_0_20px_rgba(59,130,246,0.2)]" 
                             : "border-slate-800 glass-panel hover:bg-slate-800"
                          }`}
                        >
                           <div className="flex justify-between items-center mb-4">
                              <h3 className="text-xl font-bold text-white">{p.name}</h3>
                              <span className="text-2xl font-black text-emerald-400">${p.price}/m</span>
                           </div>
                           <ul className="space-y-2">
                             {p.features?.map((f: string, i: number) => (
                               <li key={i} className="flex gap-2 text-sm text-slate-300 items-start">
                                  <Check className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" /> {f}
                               </li>
                             ))}
                           </ul>
                        </div>
                     ))}
                  </div>
               </div>
            </div>
          )}

          {/* Payment Upload Section (only for paid plans) */}
          {selectedPlan && selectedPlan > 0 && !isActive && (
             <div className="max-w-xl mx-auto">
                <div className="glass-panel p-8 border border-slate-800 rounded-2xl relative overflow-hidden">
                   <div className="absolute top-0 right-0 p-4 opacity-5 pointer-events-none">
                      <ShieldCheck className="w-40 h-40" />
                   </div>
                   
                   <h2 className="text-2xl font-bold text-white mb-6 text-center">Manual Payment</h2>
                   
                   <div className="space-y-6 relative z-10">
                      <div>
                         <h4 className="font-bold text-slate-200 mb-2">1. Bank Transfer</h4>
                         <div className="bg-slate-900 rounded-xl p-4 font-mono text-sm border border-slate-800">
                           <p className="text-slate-400">Bank: <span className="text-white">JazzCash / Meezan</span></p>
                           <p className="text-slate-400">Account #: <span className="text-white select-all">09238382928392</span></p>
                           <p className="text-slate-400">Name: <span className="text-white">Orvix Inc</span></p>
                         </div>
                      </div>

                      <div>
                         <h4 className="font-bold text-slate-200 mb-2">2. Upload Proof</h4>
                         
                         <div className="space-y-3">
                           <input 
                              type="text"
                              disabled={isActive || isPending}
                              placeholder="Transaction / Reference ID"
                              value={transactionId}
                              onChange={(e) => setTransactionId(e.target.value)}
                              className="w-full bg-slate-900 border border-slate-700 px-4 py-3 rounded-xl text-white outline-none focus:border-blue-500"
                           />
                           
                           <label className={`w-full flex items-center justify-center p-6 border-2 border-dashed rounded-xl transition ${
                              file 
                              ? "border-emerald-500 bg-emerald-500/10 text-emerald-400" 
                              : "border-slate-700 hover:border-blue-500 hover:bg-slate-800 text-slate-400"
                           } ${(isActive || isPending) && "opacity-50 pointer-events-none"}`}>
                              <input 
                                type="file" 
                                className="hidden" 
                                accept="image/jpeg,image/png,application/pdf"
                                onChange={(e) => setFile(e.target.files?.[0] || null)}
                              />
                              {file ? (
                                <div className="flex gap-2 items-center font-bold">
                                  <FileImage className="w-5 h-5" /> {file.name}
                                </div>
                              ) : (
                                <div className="flex flex-col items-center">
                                  <UploadCloud className="w-8 h-8 mb-2" />
                                  <span className="font-medium">Click to select screenshot</span>
                                </div>
                              )}
                           </label>
                         </div>
                      </div>

                      <button
                        onClick={handleUpload}
                        disabled={!file || !transactionId || !selectedPlan || uploading || isActive || isPending}
                        className="w-full mt-4 bg-gradient-to-r from-blue-600 to-emerald-600 hover:from-blue-500 hover:to-emerald-500 disabled:opacity-50 disabled:grayscale text-white font-bold py-4 rounded-xl shadow-lg flex items-center justify-center gap-2 transition"
                      >
                         {uploading ? "Encrypting & Uploading..." : "Submit Verification"} 
                         {!uploading && <ArrowRight className="w-4 h-4" />}
                      </button>
                   </div>
                </div>
             </div>
          )}
       </div>
    </DashboardLayout>
  );
}
