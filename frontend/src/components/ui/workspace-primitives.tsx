import { CircleDashed } from "lucide-react";
import type { ComponentType, ReactNode } from "react";

export function Logo() {
  return (
    <div className="brand-lockup">
      <div className="brand-mark"><span /><span /><span /><span /></div>
      <span className="brand-name">code<span>mind</span></span>
      <span className="brand-beta">BETA</span>
    </div>
  );
}

export function PageHeading({ eyebrow, title, description, action }: { eyebrow?: string; title: string; description?: string; action?: React.ReactNode }) {
  return (
    <div className="page-heading">
      <div>
        {eyebrow && <div className="eyebrow">{eyebrow}</div>}
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {action && <div className="heading-action">{action}</div>}
    </div>
  );
}

export function EmptyState({
  title,
  description,
  icon: Icon = CircleDashed,
  action
}: {
  title: string;
  description: string;
  icon?: ComponentType<{ size?: number }>;
  action?: ReactNode;
}) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon"><Icon size={22} /></div>
      <h2>{title}</h2>
      <p>{description}</p>
      {action}
    </div>
  );
}
