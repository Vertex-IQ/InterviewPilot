import { HeroSection } from "../components/landing/HeroSection"
import { FeaturesSection } from "../components/landing/FeaturesSection"
import { HowItWorksSection } from "../components/landing/HowItWorksSection"
import { CapabilitiesSection } from "../components/landing/CapabilitiesSection"
import { CTASection } from "../components/landing/CTASection"
import { Footer } from "../components/landing/Footer"

export function LandingPage() {
  return (
    <>
      <HeroSection />
      <FeaturesSection />
      <HowItWorksSection />
      <CapabilitiesSection />
      <CTASection />
      <Footer />
    </>
  )
}
