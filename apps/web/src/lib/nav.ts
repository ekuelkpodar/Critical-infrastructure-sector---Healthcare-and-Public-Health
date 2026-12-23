// The Healthcare and Public Health Atlas modules, organised into eight navigation groups. `n` is the module number.
export type Module = { n: number; href: string; title: string; purpose: string; icon: string };
export type NavGroup = { key: string; title: string; blurb: string; modules: Module[] };

export const NAV: NavGroup[] = [
  { key: "explore", title: "Explore", blurb: "Start here: the sector at a glance, on the map and as a network of ideas.", modules: [
    { n: 1, href: "/overview", title: "National Overview", purpose: "Executive healthcare and public health dashboard", icon: "LayoutDashboard" },
    { n: 2, href: "/ecosystem", title: "Sector Ecosystem", purpose: "Subsectors and how they connect", icon: "Network" },
    { n: 3, href: "/atlas", title: "Geographic Atlas", purpose: "State-level health and industry statistics", icon: "Map" },
    { n: 4, href: "/graph", title: "Knowledge Graph", purpose: "Interactive semantic relationships", icon: "Share2" },
    { n: 5, href: "/cross-sector", title: "Cross-Sector Dependencies", purpose: "Connections to other infrastructure sectors", icon: "Waypoints" },
    { n: 6, href: "/journeys", title: "Administrative Journeys", purpose: "Step through claims, admissions, referrals and reporting", icon: "Route" },
  ]},
  { key: "care", title: "Care Delivery", blurb: "Where care happens, who provides it and the conditions it addresses.", modules: [
    { n: 7, href: "/hospitals", title: "Hospitals and Health Systems", purpose: "Acute care, ownership and capacity", icon: "Hospital" },
    { n: 8, href: "/outpatient", title: "Outpatient and Ambulatory Care", purpose: "Physician offices, clinics and centers", icon: "Stethoscope" },
    { n: 9, href: "/post-acute", title: "Post-Acute and Long-Term Care", purpose: "Nursing, home health, hospice and rehabilitation", icon: "HeartHandshake" },
    { n: 10, href: "/public-health", title: "Public Health", purpose: "Surveillance, preparedness and population health", icon: "Users" },
    { n: 11, href: "/conditions", title: "Conditions and Disease Burden", purpose: "Chronic and infectious conditions with surveillance data", icon: "Activity" },
    { n: 12, href: "/facilities", title: "Care Setting Taxonomy", purpose: "Educational profiles of care settings", icon: "Building2" },
    { n: 13, href: "/organizations", title: "Organizations", purpose: "Agencies, standards bodies and associations", icon: "Landmark" },
    { n: 14, href: "/industries", title: "Industry Classification", purpose: "NAICS categories behind the statistics", icon: "Factory" },
  ]},
  { key: "economics", title: "Economics and Coverage", blurb: "How much the nation spends, who pays and who does the work - each number with its source.", modules: [
    { n: 15, href: "/economy", title: "Healthcare Economics", purpose: "National health expenditure by service and payer", icon: "TrendingUp" },
    { n: 16, href: "/insurance", title: "Insurance and Payers", purpose: "Medicare, Medicaid, private coverage and more", icon: "Wallet" },
    { n: 17, href: "/statistics", title: "National Statistics", purpose: "Every loaded indicator, with provenance", icon: "BarChart3" },
    { n: 18, href: "/workforce", title: "Healthcare Workforce", purpose: "Employment and payroll by care setting", icon: "BriefcaseMedical" },
    { n: 19, href: "/supply-chain", title: "Medical Supply Chain", purpose: "Drugs, devices and distribution relationships", icon: "GitBranch" },
  ]},
  { key: "technology", title: "Health Technology", blurb: "The systems, devices and standards that move health information.", modules: [
    { n: 20, href: "/medtech", title: "Medical Technology", purpose: "Devices, connected equipment and their oversight", icon: "HeartPulse" },
    { n: 21, href: "/ehr", title: "Electronic Health Records", purpose: "Clinical systems at the center of care", icon: "FileHeart" },
    { n: 22, href: "/interoperability", title: "Interoperability and Standards", purpose: "FHIR, X12, terminologies and exchange", icon: "Workflow" },
    { n: 23, href: "/technology", title: "Health IT Systems", purpose: "Clinical, administrative and facility systems", icon: "Cpu" },
    { n: 24, href: "/emerging-tech", title: "Emerging Technologies", purpose: "AI, telehealth, remote monitoring and more", icon: "Rocket" },
  ]},
  { key: "security", title: "Security and Safety", blurb: "How the sector protects patients, data and operations.", modules: [
    { n: 25, href: "/cyber", title: "Cybersecurity Intelligence", purpose: "Health sector cyber threats, defensively", icon: "ShieldAlert" },
    { n: 26, href: "/cyber-defense", title: "Cyber Defense Center", purpose: "Controls mapped to HHS CPGs and NIST CSF", icon: "ShieldCheck" },
    { n: 27, href: "/physical-security", title: "Physical Security", purpose: "Protecting people, places and medicines", icon: "Lock" },
    { n: 28, href: "/patient-safety", title: "Patient Safety", purpose: "Preventing avoidable harm in care", icon: "BadgeCheck" },
    { n: 29, href: "/incidents", title: "Incident Intelligence", purpose: "Lessons from public incident reviews", icon: "History" },
    { n: 30, href: "/regulations", title: "Regulatory Intelligence", purpose: "Laws, rules, standards and guidance", icon: "Scale" },
    { n: 31, href: "/emergency", title: "Emergency Preparedness", purpose: "Surge, incident command and crisis care", icon: "Siren" },
    { n: 32, href: "/resilience", title: "Resilience Intelligence", purpose: "Continuity, downtime and recovery", icon: "LifeBuoy" },
  ]},
  { key: "research", title: "Research and Simulation", blurb: "Experiment with fictional systems and follow the research.", modules: [
    { n: 33, href: "/simulation", title: "Simulation Laboratory", purpose: "Synthetic surge, supply and downtime models", icon: "FlaskConical" },
    { n: 34, href: "/research", title: "Research Intelligence", purpose: "Papers on health systems and security", icon: "BookOpen" },
    { n: 35, href: "/disease-intelligence", title: "Disease Intelligence", purpose: "Reviewed MONDO mappings to the Disease Intelligence Graph", icon: "Dna" },
  ]},
  { key: "learn", title: "Learn", blurb: "Courses, quizzes and things to share.", modules: [
    { n: 36, href: "/academy", title: "Learning Academy", purpose: "Interactive educational courses", icon: "GraduationCap" },
    { n: 37, href: "/reports", title: "Reports and Sharing", purpose: "Publish and export educational insights", icon: "FileText" },
  ]},
  { key: "data", title: "Data and Platform", blurb: "Where every number comes from, and how the Atlas connects to other platforms.", modules: [
    { n: 38, href: "/data", title: "Data and Methodology", purpose: "Dataset sources, definitions and limitations", icon: "Database" },
    { n: 39, href: "/interop", title: "Platform Interoperability", purpose: "Interchange endpoints for the 16-sector platform", icon: "Plug" },
  ]},
];

export const EXTRA_LINKS = [
  { href: "/assistant", title: "Healthcare Intelligence Assistant", purpose: "Ask questions answered from Atlas content", icon: "MessagesSquare" },
  { href: "/assessment", title: "Security Maturity Self-Assessment", purpose: "Private, voluntary organisational self-assessment", icon: "ClipboardCheck" },
];

export const ALL_MODULES: Module[] = NAV.flatMap((g) => g.modules);

export function findModule(pathname: string): { group: NavGroup; module: Module } | null {
  let best: { group: NavGroup; module: Module } | null = null;
  for (const group of NAV) for (const module of group.modules) {
    if (pathname === module.href || pathname.startsWith(module.href + "/")) {
      if (!best || module.href.length > best.module.href.length) best = { group, module };
    }
  }
  return best;
}
