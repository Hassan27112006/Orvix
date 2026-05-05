import { Navbar } from '@/components/layout/Navbar';
import { Footer } from '@/components/layout/Footer';
import { Section } from '@/components/ui/Section';

export default function PrivacyPolicy() {
  return (
    <div className="min-h-screen bg-[#0A0A0B] text-white">
      <Navbar />
      <Section className="pt-32">
        <h1 className="text-4xl font-bold mb-8">Privacy Policy</h1>
        <p className="text-gray-400 text-sm mb-4">Last updated: May 1, 2026</p>

        <div className="prose prose-invert prose-sm max-w-3xl space-y-6 text-gray-300 leading-relaxed">
          <h2 className="text-xl font-semibold text-white mt-8">1. Information We Collect</h2>
          <p>When you register for an Orvix account, we collect your full name, email address, and encrypted password. When you use our platform, we collect usage data such as learning progress, test scores, roadmap interactions, and AI mentor chat conversations to personalize your experience.</p>

          <h2 className="text-xl font-semibold text-white mt-8">2. How We Use Your Information</h2>
          <p>We use your information to: provide and maintain our services; personalize AI-generated roadmaps and adaptive tests; improve our AI algorithms; communicate with you about your account; and comply with legal obligations. We do not sell your personal data to third parties.</p>

          <h2 className="text-xl font-semibold text-white mt-8">3. Data Storage &amp; Security</h2>
          <p>Your data is stored securely using industry-standard encryption. Passwords are hashed with bcrypt. API communications are encrypted via TLS/HTTPS. We perform regular security audits and use JWT-based authentication with short-lived access tokens and secure refresh tokens.</p>

          <h2 className="text-xl font-semibold text-white mt-8">4. Data Sharing</h2>
          <p>We may share anonymized, aggregated data for analytics purposes. We share data with service providers only as necessary to operate the platform (e.g., cloud hosting, AI inference). We will comply with lawful requests from government authorities.</p>

          <h2 className="text-xl font-semibold text-white mt-8">5. Your Rights</h2>
          <p>You have the right to access, correct, or delete your personal data at any time. You may request a copy of all data we hold about you by contacting us. You can delete your account through the Settings page or by emailing us.</p>

          <h2 className="text-xl font-semibold text-white mt-8">6. Contact Us</h2>
          <p>If you have questions about this Privacy Policy, please contact us at <a href="mailto:orvix2233@gmail.com" className="text-purple-400 hover:text-purple-300">orvix2233@gmail.com</a>.</p>
        </div>
      </Section>
      <Footer />
    </div>
  );
}
