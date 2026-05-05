import React from 'react';
import { Navbar } from '@/components/layout/Navbar';
import { Footer } from '@/components/layout/Footer';
import { Button } from '@/components/ui/Button';
import { Section } from '@/components/ui/Section';
import { Card } from '@/components/ui/Card';
import Link from 'next/link';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0B] text-white">
      <Navbar />

      {/* Hero Section */}
      <section className="relative pt-40 pb-20 overflow-hidden">
        {/* Glow effects */}
        <div className="absolute top-1/4 -left-1/4 w-[600px] h-[600px] bg-purple-600/20 rounded-full blur-[120px] -z-10 pointer-events-none" />
        
        <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
          <div className="z-10 relative">
            <div className="inline-block px-3 py-1 mb-6 rounded-full bg-purple-500/10 border border-purple-500/20 text-xs font-semibold text-purple-400">
              AI-Powered Career Guidance
            </div>
            <h1 className="text-5xl lg:text-7xl font-bold tracking-tight mb-6 leading-[1.1]">
              Build Your Future <br />
              with <span className="gradient-text">Orvix</span>
            </h1>
            <p className="text-lg text-gray-400 mb-10 max-w-lg leading-relaxed">
              Orvix is your AI mentor that helps you discover the right career path, learn in-demand skills, and achieve your goals faster than ever.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 mb-12">
              <Link href="/register">
                <Button size="lg">Get Started Free</Button>
              </Link>
              <Link href="/dashboard">
                <Button variant="secondary" size="lg">View Demo</Button>
              </Link>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex -space-x-3">
                <div className="w-10 h-10 rounded-full bg-gray-800 border-2 border-[#0A0A0B]" />
                <div className="w-10 h-10 rounded-full bg-gray-700 border-2 border-[#0A0A0B]" />
                <div className="w-10 h-10 rounded-full bg-gray-600 border-2 border-[#0A0A0B]" />
                <div className="w-10 h-10 rounded-full bg-gray-500 border-2 border-[#0A0A0B]" />
              </div>
              <p className="text-sm text-gray-400 leading-snug">
                <span className="text-white font-medium">Trusted by 10,000+ learners</span><br />
                from around the world
              </p>
            </div>
          </div>
          
          <div className="relative z-10 w-full h-full lg:h-[600px] flex items-center justify-center rounded-2xl bg-gradient-to-tr from-purple-500/10 to-transparent p-1">
             <div className="w-full h-full glass-panel rounded-2xl flex flex-col p-6 overflow-hidden">
               {/* Mockup Topbar */}
               <div className="flex items-center justify-between border-b border-white/5 pb-4 mb-6">
                 <div className="flex items-center gap-2">
                   <div className="w-6 h-6 rounded-full bg-gradient-to-tr from-purple-600 to-indigo-500"/>
                   <span className="font-bold">Orvix</span>
                 </div>
                 <div className="bg-black/30 rounded-full px-4 py-1.5 text-xs text-gray-400 border border-white/5">Q Search anything...</div>
               </div>
               
               <div className="flex gap-6 h-full">
                 {/* Mockup Sidebar */}
                 <div className="w-32 hidden sm:flex flex-col gap-4 text-xs text-gray-400">
                    <div className="bg-purple-500/20 text-purple-400 px-3 py-2 rounded-lg font-medium">Dashboard</div>
                    <div className="px-3 py-2">Roadmaps</div>
                    <div className="px-3 py-2">AI Mentor</div>
                    <div className="px-3 py-2">Settings</div>
                 </div>
                 
                 {/* Mockup content */}
                 <div className="flex-1 flex flex-col gap-4">
                    <h3 className="font-semibold text-lg">Welcome back, Muneeb 👋</h3>
                    <div className="grid grid-cols-2 gap-4">
                       <div className="bg-[#111113] border border-white/5 p-4 rounded-xl">
                          <p className="text-xs text-gray-400 mb-1">Your Current Roadmap</p>
                          <h4 className="font-bold mb-4">Full Stack Developer</h4>
                          <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                             <div className="h-full bg-purple-500 w-[60%]" />
                          </div>
                          <p className="text-[10px] text-gray-500 mt-2 text-right">60% Complete</p>
                       </div>
                       <div className="bg-[#111113] border border-white/5 p-4 rounded-xl">
                          <p className="text-xs text-gray-400 mb-1">Next Milestone</p>
                          <h4 className="font-bold mb-4 text-sm">Learn React Basics</h4>
                          <button className="bg-purple-600 text-[10px] px-3 py-1.5 rounded-full font-medium">Continue</button>
                       </div>
                    </div>
                    {/* Mockup chart */}
                    <div className="flex-1 bg-[#111113] border border-white/5 rounded-xl p-4 mt-2 relative overflow-hidden">
                       <p className="text-xs text-gray-400 mb-2">Your Progress</p>
                       <svg viewBox="0 0 100 30" className="w-full h-full stroke-purple-500 fill-none" preserveAspectRatio="none">
                          <path d="M0 25 L10 20 L20 28 L30 15 L40 18 L50 5 L60 10 L70 4 L80 12 L90 2 L100 8" strokeWidth="1" />
                       </svg>
                    </div>
                 </div>
               </div>
             </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <Section id="features" className="bg-[#111113]/30">
        <div className="text-center mb-16">
          <div className="text-xs font-bold text-purple-400 tracking-widest uppercase mb-4">Features</div>
          <h2 className="text-3xl md:text-4xl font-bold mb-4">Everything you need to succeed</h2>
          <p className="text-gray-400 max-w-2xl mx-auto">Powerful tools and AI guidance to accelerate your learning journey</p>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <Card className="hover:bg-white/[0.03]">
            <div className="w-12 h-12 bg-purple-500/20 text-purple-400 rounded-xl flex items-center justify-center mb-6">
               <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>
            </div>
            <h3 className="text-xl font-bold mb-3">AI-Powered Roadmaps</h3>
            <p className="text-gray-400 text-sm mb-6 leading-relaxed">Personalized learning paths tailored to your career goals and current level.</p>
            <Link href="/register" className="text-purple-400 text-sm font-medium hover:text-purple-300 flex items-center gap-1 group">
               Learn more <span className="group-hover:translate-x-1 transition-transform">→</span>
            </Link>
          </Card>
          
          <Card className="hover:bg-white/[0.03]">
            <div className="w-12 h-12 bg-purple-500/20 text-purple-400 rounded-xl flex items-center justify-center mb-6">
               <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>
            </div>
            <h3 className="text-xl font-bold mb-3">AI Mentor</h3>
            <p className="text-gray-400 text-sm mb-6 leading-relaxed">Get 24/7 guidance from your AI mentor who understands your progress.</p>
            <Link href="/pricing" className="text-purple-400 text-sm font-medium hover:text-purple-300 flex items-center gap-1 group">
               Learn more <span className="group-hover:translate-x-1 transition-transform">→</span>
            </Link>
          </Card>

          <Card className="hover:bg-white/[0.03]">
            <div className="w-12 h-12 bg-purple-500/20 text-purple-400 rounded-xl flex items-center justify-center mb-6">
               <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 3v18h18M18 9l-5 5-4-4-5 5"/></svg>
            </div>
            <h3 className="text-xl font-bold mb-3">Progress Tracking</h3>
            <p className="text-gray-400 text-sm mb-6 leading-relaxed">Track your skills, monitor progress, and celebrate your achievements.</p>
            <Link href="/dashboard" className="text-purple-400 text-sm font-medium hover:text-purple-300 flex items-center gap-1 group">
               Learn more <span className="group-hover:translate-x-1 transition-transform">→</span>
            </Link>
          </Card>
        </div>
      </Section>

      {/* How it Works */}
      <Section id="how-it-works">
        <div className="text-center mb-20">
          <div className="text-xs font-bold text-purple-400 tracking-widest uppercase mb-4">How it works</div>
          <h2 className="text-3xl md:text-4xl font-bold">Simple steps to transform your career</h2>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center max-w-4xl mx-auto relative">
          {/* Connecting line for desktop */}
          <div className="hidden md:block absolute top-[24px] left-1/6 right-1/6 h-[1px] border-t border-dashed border-white/20 z-0" style={{ left: '16.66%', right: '16.66%', width: '66.66%' }} />
          
          <div className="relative z-10 flex flex-col items-center">
             <div className="w-12 h-12 rounded-full bg-purple-600 text-white font-bold flex items-center justify-center mb-6 shadow-[0_0_20px_rgba(124,58,237,0.4)]">1</div>
             <h3 className="text-lg font-bold mb-3">Tell us about your goals</h3>
             <p className="text-gray-400 text-sm">Share your interests and career aspirations with Orvix.</p>
          </div>
          <div className="relative z-10 flex flex-col items-center">
             <div className="w-12 h-12 rounded-full bg-purple-600 text-white font-bold flex items-center justify-center mb-6 shadow-[0_0_20px_rgba(124,58,237,0.4)]">2</div>
             <h3 className="text-lg font-bold mb-3">Get your AI roadmap</h3>
             <p className="text-gray-400 text-sm">Receive a personalized learning path crafted by AI.</p>
          </div>
          <div className="relative z-10 flex flex-col items-center">
             <div className="w-12 h-12 rounded-full bg-purple-600 text-white font-bold flex items-center justify-center mb-6 shadow-[0_0_20px_rgba(124,58,237,0.4)]">3</div>
             <h3 className="text-lg font-bold mb-3">Learn and grow</h3>
             <p className="text-gray-400 text-sm">Follow your roadmap, track progress, and achieve your goals.</p>
          </div>
        </div>
      </Section>

      {/* Pricing Section */}
      <Section id="pricing" className="bg-[#111113]/30">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">Pricing Plans</h2>
          <p className="text-gray-400 max-w-2xl mx-auto">Choose the perfect plan to turbocharge your learning</p>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          <Card className="flex flex-col h-full border-white/5 opacity-80 hover:opacity-100 transition-opacity">
            <h3 className="text-xl font-bold mb-2">Basic</h3>
            <p className="text-gray-400 text-sm mb-6">For casual learners</p>
            <div className="mb-6">
              <span className="text-4xl font-bold">$0</span>
              <span className="text-gray-400 text-sm">/mo</span>
            </div>
            <ul className="space-y-4 mb-8 flex-1 text-sm text-gray-300">
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> 1 Active Roadmap</li>
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Basic Skill Tracking</li>
            </ul>
            <Link href="/pricing" className="mt-auto">
               <Button variant="secondary" fullWidth>Get Started</Button>
            </Link>
          </Card>
          
          <Card className="flex flex-col h-full border-purple-500/50 shadow-[0_0_30px_rgba(124,58,237,0.15)] relative transform md:-translate-y-4">
            <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-purple-600 px-3 py-1 text-[10px] uppercase tracking-wider font-bold rounded-full">Most Popular</div>
            <h3 className="text-xl font-bold mb-2">Pro</h3>
            <p className="text-gray-400 text-sm mb-6">Complete AI mentorship</p>
            <div className="mb-6">
              <span className="text-4xl font-bold">$19</span>
              <span className="text-gray-400 text-sm">/mo</span>
            </div>
            <ul className="space-y-4 mb-8 flex-1 text-sm text-gray-300">
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> Unlimited Roadmaps</li>
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> Advanced Analytics</li>
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> 24/7 AI Mentor Chat</li>
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500 flex items-center justify-center font-bold text-[10px]">✓</div> Premium Content</li>
            </ul>
            <Link href="/pricing" className="mt-auto">
               <Button fullWidth>Subscribe Now</Button>
            </Link>
          </Card>

          <Card className="flex flex-col h-full border-white/5 opacity-80 hover:opacity-100 transition-opacity">
            <h3 className="text-xl font-bold mb-2">Enterprise</h3>
            <p className="text-gray-400 text-sm mb-6">For teams and schools</p>
            <div className="mb-6">
              <span className="text-4xl font-bold">$99</span>
              <span className="text-gray-400 text-sm">/mo</span>
            </div>
            <ul className="space-y-4 mb-8 flex-1 text-sm text-gray-300">
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Everything in Pro</li>
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Admin Dashboard</li>
               <li className="flex items-center gap-2"><div className="w-4 h-4 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center font-bold text-[10px]">✓</div> Team Analytics</li>
            </ul>
            <Link href="/pricing" className="mt-auto">
               <Button variant="secondary" fullWidth>Contact Sales</Button>
            </Link>
          </Card>
        </div>
      </Section>

      <Footer />
    </div>
  );
}
