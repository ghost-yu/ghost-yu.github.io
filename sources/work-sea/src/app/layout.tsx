import "./themes.css";
import "./globals.css";

import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import { Footer, Header } from "@/components";
import { defaultTheme, themes } from "@/resources";
import { work } from "@/lib/work";

// The original lettering, bundled locally so the static build does not fetch Google Fonts.
const display = localFont({
  src: "../../node_modules/@fontsource/gochi-hand/files/gochi-hand-latin-400-normal.woff2",
  weight: "400",
  variable: "--font-display",
  display: "swap",
});
const text = localFont({
  src: "../../node_modules/@fontsource-variable/shantell-sans/files/shantell-sans-latin-full-normal.woff2",
  weight: "300 800",
  variable: "--font-text",
  display: "swap",
});

export const metadata: Metadata = {
  title: { default: work.headline, template: "%s · " + work.name },
  description: work.description,
  icons: { icon: "/favicon.svg" },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#e9f4fd" },
    { media: "(prefers-color-scheme: dark)", color: "#0d1826" },
  ],
};

// Runs before the first paint: the theme and the mode the visitor chose last time, or the
// default theme in the mode their system asks for. A link can carry a choice too
// (?theme=owl&mode=dark), which is then remembered like any other. The script is a fixed
// string: the themes it may choose from are read from <html data-themes>, and the default is
// the data-theme the server already wrote, so nothing is ever spliced into code.
const themeInit = `(function(){var d=document.documentElement,t,m,q=new URLSearchParams(location.search),ok=(d.getAttribute("data-themes")||"").split(" ");
try{if(location.pathname==="/work/sea/"||location.pathname==="/work/sea")localStorage.setItem("work.view","sea")}catch(e){}
try{if(ok.indexOf(q.get("theme"))>=0)localStorage.setItem("work.sea.theme",q.get("theme"));if(q.get("mode")==="light"||q.get("mode")==="dark")localStorage.setItem("work.sea.mode",q.get("mode"));
t=localStorage.getItem("work.sea.theme");m=localStorage.getItem("work.sea.mode")}catch(e){t=q.get("theme");m=q.get("mode")}
if(ok.indexOf(t)<0)t=d.getAttribute("data-theme");
if(m!=="light"&&m!=="dark")m=window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";
d.dataset.theme=t;d.dataset.mode=m})()`;

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="zh-CN"
      data-theme={defaultTheme}
      data-themes={themes.map((theme) => theme.id).join(" ")}
      data-mode="light"
      className={`${display.variable} ${text.variable}`}
      suppressHydrationWarning
    >
      <head>
        {/* biome-ignore lint/security/noDangerouslySetInnerHtml: our own script, set before paint */}
        <script dangerouslySetInnerHTML={{ __html: themeInit }} />
        <noscript>
          <style>{".reveal{opacity:1;transform:none}"}</style>
        </noscript>
      </head>
      <body>
        <Header />
        <main>{children}</main>
        <Footer />
      </body>
    </html>
  );
}
