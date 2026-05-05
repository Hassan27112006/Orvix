"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { CheckCircle, XCircle, Clock } from "lucide-react";

interface Payment {
  id: number;
  user_email: string;
  method: string;
  transaction_id: string;
  screenshot_url: string;
  plan_name: string;
  created_at: string;
}

export default function AdminDashboard() {
  const router = useRouter();
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    api.get("/api/admin/payments/pending")
      .then((res) => {
        if (!mounted) return;
        setPayments(res.data);
      })
      .catch((err) => {
        if (!mounted) return;
        if (err?.response?.status === 403) {
           setError("Access forbidden. Admin role strictly required.");
        } else {
           setError("Failed to fetch pending requests");
        }
      })
      .finally(() => setLoading(false));

    return () => { mounted = false; };
  }, []);

  async function handleVerification(id: number, approve: boolean) {
    if (!confirm(`Are you sure you want to ${approve ? 'APPROVE' : 'REJECT'} this payment?`)) return;

    try {
      await api.post(`/api/admin/payments/${id}/verify?approve=${approve}`);
      setPayments(payments.filter(p => p.id !== id));
      alert(`Payment successfully ${approve ? 'approved' : 'rejected'}`);
    } catch (err: any) {
       const msg = err.response?.data?.detail ?? "Failed to perform verification";
       alert(msg);
    }
  }

  if (loading) {
     return <div className="p-10 text-center animate-pulse font-bold text-lg text-purple-500">Loading CMS...</div>;
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-16">
      <h1 className="text-4xl font-black mb-2 text-white">Administration Center</h1>
      <p className="text-gray-400 mb-10">Manage and verify manual payments from JazzCash, EasyPaisa, and Bank Transfers.</p>

      {error ? (
         <div className="p-8 glass-panel text-red-400 font-semibold">{error}</div>
      ) : payments.length === 0 ? (
         <div className="p-16 glass-panel text-center text-gray-500 flex flex-col items-center">
            <CheckCircle className="w-16 h-16 mb-4 text-gray-600" />
            <h2 className="text-2xl font-bold text-white">All caught up!</h2>
            <p>There are no pending payment verifications.</p>
         </div>
      ) : (
         <div className="grid gap-6">
            {payments.map(payment => (
               <div key={payment.id} className="glass-panel p-6 flex flex-col md:flex-row gap-6 relative">
                 <div className="absolute top-4 right-4 bg-orange-500/20 text-orange-400 text-xs font-bold px-3 py-1 rounded-full flex items-center gap-2">
                   <Clock className="w-3 h-3" /> PENDING
                 </div>

                 <div className="w-full md:w-1/3 bg-black/60 rounded-xl overflow-hidden border border-white/5 relative min-h-[200px]">
                   {payment.screenshot_url ? (
                     // eslint-disable-next-line @next/next/no-img-element
                     <img src={`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}${payment.screenshot_url}`} className="object-cover w-full h-full absolute inset-0" alt="Receipt Upload" />
                   ) : (
                     <div className="absolute inset-0 flex items-center justify-center text-gray-500 text-sm">No Image Uploaded</div>
                   )}
                 </div>

                 <div className="flex-1 flex flex-col justify-center">
                   <h3 className="text-2xl font-bold text-purple-300">{payment.user_email}</h3>
                   <div className="grid grid-cols-2 gap-4 my-4">
                     <div>
                       <div className="text-xs text-gray-500 uppercase tracking-wider font-bold">Method</div>
                       <div className="font-semibold text-white">{payment.method}</div>
                     </div>
                     <div>
                       <div className="text-xs text-gray-500 uppercase tracking-wider font-bold">Transaction ID</div>
                       <div className="font-mono text-purple-400 font-bold">{payment.transaction_id}</div>
                     </div>
                     <div>
                       <div className="text-xs text-gray-500 uppercase tracking-wider font-bold">Plan Target</div>
                       <div className="font-semibold text-white">{payment.plan_name}</div>
                     </div>
                     <div>
                       <div className="text-xs text-gray-500 uppercase tracking-wider font-bold">Submitted</div>
                       <div className="font-semibold text-white">{new Date(payment.created_at).toLocaleString()}</div>
                     </div>
                   </div>

                   <div className="flex gap-4 mt-2">
                     <button onClick={() => handleVerification(payment.id, true)} className="flex-1 bg-purple-600 hover:bg-purple-500 text-white font-bold py-3 rounded-lg flex items-center justify-center gap-2 transition">
                       <CheckCircle className="w-5 h-5" /> VERIFY & ACTIVATE
                     </button>
                     <button onClick={() => handleVerification(payment.id, false)} className="flex-1 bg-red-600/20 hover:bg-red-600/40 text-red-500 border border-red-500/50 font-bold py-3 rounded-lg flex items-center justify-center gap-2 transition">
                       <XCircle className="w-5 h-5" /> REJECT
                     </button>
                   </div>
                 </div>
               </div>
            ))}
         </div>
      )}
    </div>
  );
}
