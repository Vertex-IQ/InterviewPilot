import { HeroSection } from "../components/landing/HeroSection"
import { AdaptiveFlowSection } from "../components/landing/AdaptiveFlowSection"
import { FeaturesSection } from "../components/landing/FeaturesSection"
import { HowItWorksSection } from "../components/landing/HowItWorksSection"
import { CapabilitiesSection } from "../components/landing/CapabilitiesSection"
import { CTASection } from "../components/landing/CTASection"
import { Footer } from "../components/landing/Footer"

export function LandingPage() {
  return (
    <>
      <HeroSection />
      <AdaptiveFlowSection />
      <FeaturesSection />
      <HowItWorksSection />
      <CapabilitiesSection />
      <CTASection />
      <Footer />
    </>
  )
}
