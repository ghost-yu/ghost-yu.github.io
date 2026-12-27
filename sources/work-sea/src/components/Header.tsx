import { work } from "@/lib/work";
import { Nav } from "./Nav";
import { ThemePicker } from "./ThemePicker";

export function Header() {
  return (
    <header className="header">
      <div className="wrap">
        <a href="/" className="brand" aria-label={work.name + " · 首页"}>
          {/* biome-ignore lint/a11y/useAltText: the name is right beside it */}
          <img src="/favicon.svg" width={30} height={30} alt="" />
          {work.name}
        </a>
        <Nav className="nav" />
        <ThemePicker />
      </div>
      <Nav className="mobile-nav" />
    </header>
  );
}
