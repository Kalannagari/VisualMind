import Link from "next/link";
import { Layers3 } from "lucide-react";
export function Header() {
  return (
    <header>
      <Link className="brand" href="/">
        <Layers3 size={24} />
        VisualMind
      </Link>
      <nav>
        <Link href="/">Studio</Link>
        <Link href="/library">Library</Link>
        <Link href="/account">Account</Link>
      </nav>
    </header>
  );
}
export const stages = [
  "Understanding your question",
  "Preparing the explanation",
  "Designing visual scenes",
  "Validating animations",
  "Finalizing your lesson",
];
export function Processing({ stage }: { stage: string }) {
  return (
    <section aria-live="polite">
      <h1>Preparing your lesson</h1>
      <ol className="stages">
        {stages.map((s) => (
          <li key={s} aria-current={s === stage ? "step" : undefined}>
            {s}
          </li>
        ))}
      </ol>
    </section>
  );
}
export function Workspace({
  navigation,
  canvas,
  explanation,
}: {
  navigation: React.ReactNode;
  canvas: React.ReactNode;
  explanation: React.ReactNode;
}) {
  return (
    <div className="workspace">
      <aside>{navigation}</aside>
      <section>{canvas}</section>
      <aside>{explanation}</aside>
    </div>
  );
}
