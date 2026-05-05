'use client';
import React, { useEffect, useState } from 'react';
import { Card } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { api } from '@/lib/api';
import toast from 'react-hot-toast';
import { useRouter } from 'next/navigation';

export default function PricingPage() {
  const router = useRouter();
  const [plans, setPlans] = useState<any[]>([]);

  useEffect(() => {
    // Fetch plans just in case we need dynamic data. For now, rely on hardcoded UI to match the exact design.
    api.get('/api/subscriptions/plans').then(res => setPlans(res.data)).catch(console.error);
  }, []);

  const handleSubscribe = async (planName: string) => {
    // Simulate navigation to dashboard or triggering subscription flow
    toast.success(`Selected ${planName} plan!`);
    router.push('/dashboard');
  };

  return (
    <div className="min-h-screen bg-[#0A0A0B] text-white py-20 px-6">
      <div className="text-center mb-16 pt-10">
        <h2 className="text-3xl md:text-4xl font-bold mb-4">Pricing Plans</h2>
        <p className="text-gray-400 max-w-2xl mx-auto">Choose the perfect plan to turbocharge your learning</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
        <Card className="flex flex-col h-full border-white/5 opacity-80 hover:opacity-100 transition-opacity">
          <h3 className="text-xl font-bold mb-2">Basic (Free)</h3>
          <p className="text-gray-400 text-sm mb-6">For casual learners</p>
          <div className="mb-6">
            <span className="text-4xl font-bold">$0</span>
            <span className="text-gray-400 text-sm">/mo</span>
          </div>
          <ul className="space-y-4 mb-8 flex-1 text-sm text-gray-300">
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> 1 Active Roadmap
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Powered by Gemini AI
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Basic Skill Tracking
            </li>
          </ul>
          <Button variant="secondary" fullWidth onClick={() => handleSubscribe('Free')}>
            Current Plan
          </Button>
        </Card>

        <Card className="flex flex-col h-full border-purple-500/50 shadow-[0_0_30px_rgba(124,58,237,0.15)] relative transform md:-translate-y-4">
          <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-purple-600 px-3 py-1 text-[10px] uppercase tracking-wider font-bold rounded-full">Most Popular</div>
          <h3 className="text-xl font-bold mb-2">Premium</h3>
          <p className="text-gray-400 text-sm mb-6">Complete AI mentorship</p>
          <div className="mb-6">
            <span className="text-4xl font-bold">$19</span>
            <span className="text-gray-400 text-sm">/mo</span>
          </div>
          <ul className="space-y-4 mb-8 flex-1 text-sm text-gray-300">
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> Unlimited Roadmaps
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> Powered by OpenAI GPT-4
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> 24/7 AI Mentor Chat
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> Advanced Analytics
            </li>
          </ul>
          <Button fullWidth onClick={() => handleSubscribe('Premium')}>
            Upgrade to Premium
          </Button>
        </Card>

        <Card className="flex flex-col h-full border-white/5 opacity-80 hover:opacity-100 transition-opacity">
          <h3 className="text-xl font-bold mb-2">Enterprise</h3>
          <p className="text-gray-400 text-sm mb-6">For teams and schools</p>
          <div className="mb-6">
            <span className="text-4xl font-bold">$99</span>
            <span className="text-gray-400 text-sm">/mo</span>
          </div>
          <ul className="space-y-4 mb-8 flex-1 text-sm text-gray-300">
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Everything in Premium
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Admin Dashboard
            </li>
            <li className="flex items-center gap-2">
              <div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Team Analytics
            </li>
          </ul>
          <Button variant="secondary" fullWidth onClick={() => handleSubscribe('Enterprise')}>
            Contact Sales
          </Button>
        </Card>
      </div>
    </div>
  );
}
