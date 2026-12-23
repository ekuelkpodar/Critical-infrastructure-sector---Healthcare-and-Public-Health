import {
  Activity, BadgeCheck, BarChart3, BookOpen, BriefcaseMedical, Building2, ClipboardCheck, Cpu, Database, Dna, Factory, FileHeart, FileText, FlaskConical,
  GitBranch, GraduationCap, HeartHandshake, HeartPulse, History, Hospital, Landmark, LayoutDashboard, LifeBuoy, Lock, Map, MessagesSquare, Network, Plug,
  Rocket, Route, Scale, Share2, ShieldAlert, ShieldCheck, Siren, Stethoscope, TrendingUp, Users, Wallet, Waypoints, Workflow, Circle, type LucideIcon,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  Activity, BadgeCheck, BarChart3, BookOpen, BriefcaseMedical, Building2, ClipboardCheck, Cpu, Database, Dna, Factory, FileHeart, FileText, FlaskConical,
  GitBranch, GraduationCap, HeartHandshake, HeartPulse, History, Hospital, Landmark, LayoutDashboard, LifeBuoy, Lock, Map, MessagesSquare, Network, Plug,
  Rocket, Route, Scale, Share2, ShieldAlert, ShieldCheck, Siren, Stethoscope, TrendingUp, Users, Wallet, Waypoints, Workflow,
};

export function Icon({ name, size = 16, className }: { name: string; size?: number; className?: string }) {
  const C = ICONS[name] ?? Circle;
  return <C size={size} className={className} aria-hidden />;
}
