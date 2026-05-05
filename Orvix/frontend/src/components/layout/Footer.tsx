import React from 'react';
import Link from 'next/link';

export function Footer() {
  return (
    <footer className="border-t border-white/10 bg-[#060608] pt-16 pb-8">
      <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 md:grid-cols-4 gap-12 mb-12">
        <div className="col-span-1 md:col-span-2">
          <Link href="/" className="flex items-center gap-2 mb-4">
            <div className="w-6 h-6 rounded-full bg-gradient-to-tr from-purple-600 to-indigo-500" />
            <span className="text-xl font-bold text-white tracking-tight">Orvix</span>
          </Link>
          <p className="text-gray-400 text-sm max-w-sm mb-6 leading-relaxed">
            Your personal AI mentor that helps you discover the right career path, learn in-demand skills, and achieve your goals faster than ever.
          </p>
          <a href="mailto:orvix2233@gmail.com" className="text-purple-400 text-sm font-medium hover:text-purple-300">
            orvix2233@gmail.com
          </a>
        </div>
        
        <div>
          <h4 className="text-white font-semibold mb-4">Platform</h4>
          <ul className="space-y-3 text-sm text-gray-400">
            <li><Link href="#features" className="hover:text-purple-400 transition">Features</Link></li>
            <li><Link href="/roadmap" className="hover:text-purple-400 transition">Roadmaps</Link></li>
            <li><Link href="#pricing" className="hover:text-purple-400 transition">Pricing</Link></li>
            <li><Link href="/login" className="hover:text-purple-400 transition">Log in</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="text-white font-semibold mb-4">Legal</h4>
          <ul className="space-y-3 text-sm text-gray-400">
            <li><Link href="/privacy" className="hover:text-purple-400 transition">Privacy Policy</Link></li>
            <li><Link href="/terms" className="hover:text-purple-400 transition">Terms of Service</Link></li>
            <li><Link href="/cookies" className="hover:text-purple-400 transition">Cookie Policy</Link></li>
          </ul>
        </div>
      </div>
      
      <div className="max-w-7xl mx-auto px-6 border-t border-white/5 pt-8 flex flex-col md:flex-row items-center justify-between">
        <p className="text-gray-500 text-xs">© 2026 Orvix. All rights reserved.</p>
        <div className="flex gap-4 mt-4 md:mt-0">
          <div className="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition cursor-pointer">
            <span className="text-gray-400 text-xs">X</span>
          </div>
          <div className="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition cursor-pointer">
            <span className="text-gray-400 text-xs">IN</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
