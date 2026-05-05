import { Navbar } from '@/components/layout/Navbar';
import { Footer } from '@/components/layout/Footer';
import { Section } from '@/components/ui/Section';

export default function CookiePolicy() {
  return (
    <div className="min-h-screen bg-[#0A0A0B] text-white">
      <Navbar />
      <Section className="pt-32">
        <h1 className="text-4xl font-bold mb-8">Cookie Policy</h1>
        <p className="text-gray-400 text-sm mb-4">Last updated: May 1, 2026</p>

        <div className="prose prose-invert prose-sm max-w-3xl space-y-6 text-gray-300 leading-relaxed">
          <h2 className="text-xl font-semibold text-white mt-8">1. What Are Cookies</h2>
          <p>Cookies are small text files placed on your device when you visit a website. They are widely used to make websites work efficiently and to provide information to website operators. Orvix uses cookies to enhance your experience on our platform.</p>

          <h2 className="text-xl font-semibold text-white mt-8">2. Cookies We Use</h2>
          <p><strong className="text-white">Essential Cookies:</strong> Required for authentication (JWT access tokens stored in HTTP-only cookies), CSRF protection tokens, and session management. These cannot be disabled as they are necessary for the platform to function.</p>
          <p><strong className="text-white">Preference Cookies:</strong> Store your UI preferences such as theme settings and dashboard layout configurations via localStorage.</p>
          <p><strong className="text-white">Analytics Cookies:</strong> We may collect anonymized usage analytics to understand how users interact with the platform and improve our services.</p>

          <h2 className="text-xl font-semibold text-white mt-8">3. Third-Party Cookies</h2>
          <p>We do not use third-party advertising cookies. If we integrate third-party services (e.g., payment processors), they may set their own cookies subject to their own privacy policies.</p>

          <h2 className="text-xl font-semibold text-white mt-8">4. Managing Cookies</h2>
          <p>You can control cookies through your browser settings. Disabling essential cookies may limit your ability to use certain features of the platform, particularly authentication and secure access.</p>

          <h2 className="text-xl font-semibold text-white mt-8">5. Contact</h2>
          <p>For questions about our use of cookies, contact us at <a href="mailto:orvix2233@gmail.com" className="text-purple-400 hover:text-purple-300">orvix2233@gmail.com</a>.</p>
        </div>
      </Section>
      <Footer />
    </div>
  );
}
